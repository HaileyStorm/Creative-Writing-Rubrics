"""Command-line interface for HBQ-RS compile, score, export, and judge rendering."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
import time
from typing import Any, Callable, Sequence

from jsonschema import Draft202012Validator

from . import __version__, runner
from .core import (
    HBQError,
    _normalize_verdict_records,
    _write_stdout_utf8,
    compile_bundle,
    compiled_questions,
    load_bundles,
    load_data,
    load_modules,
    load_verdicts,
    resolve_bundle,
    score_bundle as score_bundle_v1,
    task_contract_schema_name,
    validate_registry,
    walk_tree,
    write_data,
)
from .scoring_v2 import IMPORT_ADMISSION_POLICIES, admitted_artifact_id, score_bundle as score_bundle_v2, validate_import_admission
from .selector_integrity import COVERAGE, HISTORICAL, POLICIES, UNIQUE, UNIQUE_EXACT, admit_bundle_selectors, selector_integrity_errors
from .pack import pack_book
from .paths import book_root, bundles_path, prompts_dir, registry_path, schema_dir
from . import coverage_boundary
from .runner_v2 import run_judge
from .html_config import render_workflow_configurator
from .html_report import render_html_report, render_html_scorecard, write_workflow_html_exports
from .html_status import render_workflow_status, summarize_workflow_progress
from .html_weights import render_weight_configurator
from .longform import segment_longform
from .longform_runner_v2 import run_longform_judge
from .weights import make_weight_profile, materialize_weight_profile
from .batch import run_longform_batch
from .strict_input import POLICY as STRICT_VERDICT_INPUT_POLICY, POLICIES as STRICT_INPUT_POLICIES, load_structured_input, load_verdict_input


def _cmd_check_form(args: argparse.Namespace) -> int:
    from .fixed_form import main as check_form_main
    return check_form_main(["--form", args.form, "--convention", args.convention] + (["--text"] if args.text else []) + [args.stanzas])


def _load_registry(args: argparse.Namespace) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    return load_modules(args.registry), load_bundles(args.bundles)


def _load_task_contract(path: str | None, *, loader: Callable[[str], Any] = load_data) -> dict[str, Any] | None:
    if path is None:
        return None
    value = loader(path)
    if not isinstance(value, dict):
        raise HBQError("Task contract must be a JSON or YAML object")
    errors = sorted(
        Draft202012Validator(load_data(schema_dir() / task_contract_schema_name(value))).iter_errors(value),
        key=lambda error: list(error.path),
    )
    if errors:
        raise HBQError(f"Task contract violates its strict schema: {errors[0].message}")
    return value


def _load_weight_profile(path: str | None, *, loader: Callable[[str], Any] = load_data) -> dict[str, Any] | None:
    if path is None:
        return None
    value = loader(path)
    if not isinstance(value, dict):
        raise HBQError("Weight profile must be a JSON or YAML object")
    return value


def _load_hierarchical_score_profile(path: str | None) -> dict[str, Any] | None:
    if path is None:
        return None
    value = load_data(path)
    if not isinstance(value, dict):
        raise HBQError("Hierarchical score profile must be a JSON or YAML object")
    return _load_hierarchical_score_profile_from_value(value)


def _cmd_init_score_profile(args: argparse.Namespace) -> int:
    source = Path(args.artifact)
    text = runner._read_text_record(source)["text"]
    segmentation = segment_longform(
        text, artifact_id=source.stem or "artifact", segmentation_version=args.segmentation_version
    )
    eligible_units = [
        unit for unit in segmentation["units"] if unit["local_evaluation"]["eligible"]
    ]
    by_ordinal = {unit["ordinal"]: unit for unit in eligible_units}
    requested_ordinals = list(dict.fromkeys(args.unfinished_unit_ordinal))
    missing = sorted(set(requested_ordinals) - set(by_ordinal))
    if missing:
        available = ", ".join(str(ordinal) for ordinal in sorted(by_ordinal))
        raise HBQError(
            "Unfinished unit ordinals are not eligible source units: "
            + ", ".join(str(ordinal) for ordinal in missing)
            + f"; eligible ordinals are {available}"
        )
    profile: dict[str, Any] = {
        "profile_version": 1,
        "profile_id": args.profile_id,
        "global_weight": args.global_weight,
        "local_weight": args.local_weight,
        "local_reducer": args.local_reducer,
    }
    if requested_ordinals:
        profile["unfinished_unit_ids"] = [by_ordinal[ordinal]["unit_id"] for ordinal in requested_ordinals]
        profile["unfinished_unit_weight"] = args.unfinished_unit_weight
    if args.prologue_epilogue_weight is not None:
        profile["prologue_epilogue_weight"] = args.prologue_epilogue_weight
    _load_hierarchical_score_profile_from_value(profile)
    write_data(args.output, profile, fmt="json")
    return 0


def _load_hierarchical_score_profile_from_value(value: dict[str, Any]) -> dict[str, Any]:
    errors = sorted(
        Draft202012Validator(
            load_data(schema_dir() / "hbq_hierarchical_score_profile.schema.json")
        ).iter_errors(value),
        key=lambda error: list(error.path),
    )
    if errors:
        raise HBQError(f"Hierarchical score profile violates its strict schema: {errors[0].message}")
    total = float(value["global_weight"]) + float(value["local_weight"])
    if not math.isfinite(total) or total <= 0:
        raise HBQError("global_weight and local_weight must have a positive sum")
    return value


def _cmd_render_report(args: argparse.Namespace) -> int:
    report = load_data(args.report)
    if not isinstance(report, dict):
        raise HBQError("Long-form report must be a JSON or YAML object")
    html = (
        render_html_scorecard(
            report,
            layout=args.card_layout,
        )
        if args.scorecard
        else render_html_report(report, title=args.title)
    )
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")
    return 0


def _cmd_workflow_readiness(args: argparse.Namespace) -> int:
    from .readiness import workflow_scorer_readiness

    write_data(None, workflow_scorer_readiness(args.output_dir, input_policy=args.input_policy), fmt="json")
    return 0


def _cmd_configure(args: argparse.Namespace) -> int:
    modules, bundles = _load_registry(args)
    catalog = {
        "modules": [
            {
                key: module.get(key)
                for key in (
                    "module_id", "title", "description", "artifact_types", "valid_scopes"
                )
            }
            for module in modules
        ],
        "bundles": [
            {
                key: bundle.get(key)
                for key in (
                    "bundle_id", "title", "description", "artifact_types", "valid_scopes", "module_ids"
                )
            }
            for bundle in bundles
        ],
    }
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render_workflow_configurator(catalog, title=args.title), encoding="utf-8")
    return 0


def _cmd_init_weight_profile(args: argparse.Namespace) -> int:
    modules, bundles = _load_registry(args)
    profile = make_weight_profile(
        modules,
        resolve_bundle(bundles, args.bundle_id),
        profile_id=args.profile_id,
    )
    write_data(args.output, profile, fmt=args.format)
    return 0


def _cmd_status(args: argparse.Namespace) -> int:
    target = Path(args.output or Path(args.output_dir) / "status.html").resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    while True:
        progress = summarize_workflow_progress(args.output_dir)
        rendered = render_workflow_status(
            progress,
            refresh_seconds=args.interval if args.watch else None,
        )
        temporary = target.with_name(f".{target.name}.tmp")
        temporary.write_text(rendered, encoding="utf-8")
        temporary.replace(target)
        if not args.watch or progress["complete"]:
            write_data(None, {**progress, "status_html": str(target)}, fmt="json")
            return 0
        time.sleep(args.interval)


def _cmd_configure_weights(args: argparse.Namespace) -> int:
    modules, bundles = _load_registry(args)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        render_weight_configurator(
            modules,
            resolve_bundle(bundles, args.bundle_id),
            title=args.title,
        ),
        encoding="utf-8",
    )
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    modules, bundles = _load_registry(args)
    module_schema = load_data(args.module_schema) if args.module_schema else None
    bundle_schema = load_data(args.bundle_schema) if args.bundle_schema else None
    errors = validate_registry(
        modules,
        bundles,
        module_schema=module_schema,
        bundle_schema=bundle_schema,
    )
    if args.selector_policy != HISTORICAL:
        errors.extend(selector_integrity_errors(modules, bundles, require_coverage=args.selector_policy in (COVERAGE, UNIQUE)))
    try:
        question_count = sum(1 for module in modules for _ in walk_tree(module.get("tree", [])))
    except HBQError:
        # The validation errors already explain why this tree cannot be walked.
        question_count = None
    report = {
        "valid": not errors,
        "module_count": len(modules),
        "bundle_count": len(bundles),
        "question_count": question_count,
        "errors": errors,
    }
    write_data(args.output, report, fmt=args.format)
    return 0 if not errors else 1


def _cmd_compile(args: argparse.Namespace) -> int:
    modules, bundles = _load_registry(args)
    source_bundle = resolve_bundle(bundles, args.bundle_id)
    admit_bundle_selectors(modules, source_bundle, args.selector_policy)
    modules, bundle, _ = materialize_weight_profile(
        modules,
        source_bundle,
        _load_weight_profile(args.weight_profile),
    )
    packet = compile_bundle(
        modules,
        bundle,
        task_contract=_load_task_contract(args.task_contract),
    )
    write_data(args.output, packet, fmt=args.format)
    return 0


def _cmd_score(args: argparse.Namespace) -> int:
    modules, bundles = _load_registry(args)
    source_bundle = resolve_bundle(bundles, args.bundle_id)
    if args.selector_policy is not None:
        admit_bundle_selectors(modules, source_bundle, args.selector_policy)
    auxiliary_receipts: dict[str, dict[str, str] | None] = {"task_contract": None, "weight_profile": None}

    def read_auxiliary(path: str, kind: str) -> Any:
        value, auxiliary_receipts[kind] = load_structured_input(path, policy=args.auxiliary_input_policy)
        return value

    weight_loader = (lambda path: read_auxiliary(path, "weight_profile")) if (
        args.auxiliary_input_policy in STRICT_INPUT_POLICIES
    ) else load_data
    modules, bundle, weight_audit = materialize_weight_profile(
        modules,
        source_bundle,
        _load_weight_profile(args.weight_profile, loader=weight_loader),
    )
    scorer = score_bundle_v1 if args.report_version == 1 else score_bundle_v2
    input_receipt = None
    if args.verdict_input_policy in STRICT_INPUT_POLICIES:
        value, input_receipt = load_verdict_input(args.verdicts, policy=args.verdict_input_policy)
        verdicts = _normalize_verdict_records(value, reject_conflicting_compact_ids=True)
    else:
        verdicts = load_verdicts(
            args.verdicts, reject_conflicting_compact_ids=args.admission_policy in IMPORT_ADMISSION_POLICIES[2:]
        )
    if args.admission_policy == "historical_permissive_v1" and any(
        "evidence" in record and not isinstance(record["evidence"], list)
        for record in verdicts
    ):
        print(
            "Warning: historical scoring received non-array evidence; it does not validate "
            "evidence structure. For new imports use --admission-policy strict_import_v7.",
            file=sys.stderr,
        )
    contract_loader = (lambda path: read_auxiliary(path, "task_contract")) if (
        args.auxiliary_input_policy in STRICT_INPUT_POLICIES
    ) else load_data
    task_contract = _load_task_contract(args.task_contract, loader=contract_loader)
    admission = validate_import_admission(
        modules, bundle, verdicts, artifact_id=args.artifact_id,
        task_contract=task_contract, admission_policy=args.admission_policy,
    )
    report = scorer(
        modules,
        bundle,
        verdicts,
        artifact_id=admitted_artifact_id(args.artifact_id, task_contract, admission),
        task_contract=task_contract,
    )
    coverage_boundary.apply_policy(report, modules, bundle, task_contract=task_contract,
                                   policy=args.coverage_threshold_policy)
    if admission is not None:
        report["import_admission"] = admission
    if args.selector_policy is not None:
        report["selector_policy"] = args.selector_policy
    if input_receipt is not None:
        report["verdict_input"] = input_receipt
    if args.auxiliary_input_policy in STRICT_INPUT_POLICIES:
        report["score_auxiliary_inputs"] = {"policy": args.auxiliary_input_policy, **auxiliary_receipts}
    report["weight_profile"] = weight_audit
    write_data(args.output, report, fmt=args.format)
    return 0


def _cmd_list(args: argparse.Namespace) -> int:
    modules, bundles = _load_registry(args)
    if args.what == "modules":
        output = [
            {
                "module_id": item["module_id"],
                "title": item.get("title"),
                "kind": item.get("kind"),
                "artifact_types": item.get("artifact_types", []),
                "valid_scopes": item.get("valid_scopes", []),
            }
            for item in modules
        ]
    else:
        output = [
            {
                "bundle_id": item["bundle_id"],
                "title": item.get("title"),
                "artifact_types": item.get("artifact_types", []),
                "valid_scopes": item.get("valid_scopes", []),
            }
            for item in bundles
        ]
    write_data(args.output, output, fmt=args.format)
    return 0


def _cmd_show(args: argparse.Namespace) -> int:
    modules, bundles = _load_registry(args)
    module_index = {item["module_id"]: item for item in modules}
    if args.identifier in module_index:
        write_data(args.output, module_index[args.identifier], fmt=args.format)
        return 0
    bundle = resolve_bundle(bundles, args.identifier)
    compiled = compile_bundle(modules, bundle)
    output = {
        "bundle": {
            "bundle_id": bundle.get("bundle_id"),
            "title": bundle.get("title"),
            "description": bundle.get("description"),
            "artifact_types": bundle.get("artifact_types", []),
            "valid_scopes": bundle.get("valid_scopes", []),
            "domains": bundle.get("domains", []),
        },
        "module_ids": bundle.get("module_ids", []),
        "compiled_counts": {
            "domain_questions": len(compiled.get("domain_questions", [])),
            "hard_gates": len(compiled.get("hard_gates", [])),
            "penalty_groups": len(compiled.get("penalty_groups", [])),
            "supplemental_questions": len(compiled.get("supplemental_questions", [])),
        },
    }
    write_data(args.output, output, fmt=args.format)
    return 0


def _cmd_export(args: argparse.Namespace) -> int:
    modules, bundles = _load_registry(args)
    if args.bundle_id:
        bundle = resolve_bundle(bundles, args.bundle_id)
        admit_bundle_selectors(modules, bundle, args.selector_policy)
        compiled = compile_bundle(modules, bundle)
        rows = []
        for item in compiled_questions(compiled):
            question = dict(item["question"])
            rows.append(
                {
                    "bundle_id": args.bundle_id,
                    "module_id": item.get("module_id"),
                    "domain_id": item.get("domain_id"),
                    "role": item.get("role"),
                    "question_id": question.get("id"),
                    "criterion_key": question.get("criterion_key"),
                    "text": question.get("text"),
                    "question_type": question.get("question_type"),
                    "weight": question.get("weight"),
                    "severity": question.get("severity"),
                }
            )
    else:
        rows = []
        for module in modules:
            for leaf, group_ids, _weight in walk_tree(module.get("tree", [])):
                rows.append(
                    {
                        "module_id": module["module_id"],
                        "module_title": module.get("title"),
                        "kind": module.get("kind"),
                        "group_ids": list(group_ids),
                        "question_id": leaf.get("id"),
                        "criterion_key": leaf.get("criterion_key"),
                        "text": leaf.get("text"),
                        "question_type": leaf.get("question_type"),
                        "weight": leaf.get("weight"),
                        "severity": leaf.get("severity"),
                    }
                )
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
            encoding="utf-8",
        )
    else:
        _write_stdout_utf8("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
    return 0


def _read_prompt(name: str) -> str:
    path = prompts_dir() / "judge" / name
    return str(runner._read_text_record(path)["text"]).strip()


def _cmd_render_judge(args: argparse.Namespace) -> int:
    modules, bundles = _load_registry(args)
    task_contract = _load_task_contract(args.task_contract)
    bundle = resolve_bundle(bundles, args.bundle_id)
    admit_bundle_selectors(modules, bundle, args.selector_policy)
    compiled = compile_bundle(
        modules,
        bundle,
        task_contract=task_contract,
    )
    role_order = {"hard_gate": 0, "domain": 1, "penalty": 2, "supplemental": 3}
    questions = sorted(
        compiled_questions(compiled), key=lambda item: role_order.get(str(item.get("role")), 99)
    )
    if args.question_id:
        questions = [item for item in questions if item["question"].get("id") == args.question_id]
        if not questions:
            raise HBQError(f"Question {args.question_id!r} is not in bundle {args.bundle_id!r}")
    elif args.question_ids:
        requested = set(args.question_ids)
        available = {str(item["question"]["id"]) for item in questions}
        missing = requested - available
        if missing:
            raise HBQError(f"Question IDs are not in {args.bundle_id}: {', '.join(sorted(missing))}")
        questions = [item for item in questions if item["question"]["id"] in requested]
    artifact_path = Path(args.artifact) if args.artifact else None
    artifact_id = args.artifact_id or (artifact_path.stem if artifact_path else "render-only")
    if task_contract is not None:
        if task_contract.get("artifact_id") != artifact_id:
            raise HBQError("Task contract artifact_id does not match rendered artifact_id")
        contract_path = Path(args.task_contract)
        contract_record = runner._manifest_inputs([runner._read_text_record(contract_path)])[0]
        contract_record["contract_id"] = task_contract.get("contract_id")
        runner._scope_compatibility(
            task_contract=task_contract,
            task_contract_record=contract_record,
            artifact_id=artifact_id,
            bundle_id=args.bundle_id,
            scope_compatibility_override_path=args.scope_compatibility_override,
            longform_scope_compatibility_proof=None,
            bundle_metadata=bundle,
        )
    elif args.scope_compatibility_override:
        raise HBQError("Scope compatibility override requires --task-contract")
    artifact = (
        runner._read_text_record(artifact_path)
        if artifact_path is not None
        else {"name": "render-only", "text": ""}
    )
    contexts = [runner._read_text_record(Path(path)) for path in args.context]
    for record in [artifact, *contexts]:
        runner._warn_control_characters(record)
    prompt_parts = [_read_prompt("BINARY_EVALUATION_PROMPT.md")]
    if args.strict_ai:
        prompt_parts.insert(0, _read_prompt("JUDGE_PREFIX.md"))
    profile_context = runner._bundle_profile_judge_context(bundle, modules)
    text = runner._render_prompt(
        binary_prompt="\n\n".join(prompt_parts),
        artifact=artifact,
        contexts=contexts,
        bundle_id=args.bundle_id,
        artifact_id=artifact_id,
        questions=questions,
        task_contract_context=(
            runner._task_contract_judge_context(task_contract) if task_contract is not None else None
        ),
        profile_judge_context=profile_context,
        prompt_rendering_version=(
            (runner.PROFILE_QUOTE_GUIDANCE_PROMPT_RENDERING_VERSION if profile_context else runner.QUOTE_GUIDANCE_PROMPT_RENDERING_VERSION)
            if getattr(args, "clarify_quote_sources", False) else
            (runner.PROFILE_PROMPT_RENDERING_VERSION if profile_context else runner.PROMPT_RENDERING_VERSION)
        ),
        provider=args.provider,
        model=args.model,
    )
    if args.output:
        Path(args.output).write_bytes(text.encode("utf-8"))
    elif getattr(sys.stdout, "buffer", None) is not None and not sys.stdout.isatty():
        sys.stdout.buffer.write(text.encode("utf-8"))
    else:
        print(text, end="")
    return 0


def _cmd_pack(args: argparse.Namespace) -> int:
    summary = pack_book(Path(args.root) if args.root else None)
    write_data(args.output, summary, fmt=args.format)
    return 0


def _cmd_judge(args: argparse.Namespace) -> int:
    if args.upgrade_legacy_normalization and not args.resume:
        raise HBQError("--upgrade-legacy-normalization requires --resume")
    summary = run_judge(
        artifact_path=args.artifact,
        bundle_id=args.bundle_id,
        provider=args.provider,
        model=args.model,
        output_dir=args.output_dir,
        registry=args.registry,
        bundles=args.bundles,
        context_paths=args.context,
        task_contract_path=args.task_contract,
        scope_compatibility_override_path=args.scope_compatibility_override,
        weight_profile=_load_weight_profile(args.weight_profile),
        question_ids=args.question_id,
        batch_size=args.batch_size,
        batch_attempts=args.batch_attempts,
        base_url=args.base_url,
        api_key_env=args.api_key_env,
        temperature=args.temperature,
        allow_model_mismatch=args.allow_model_mismatch,
        reasoning=args.reasoning,
        codex_bin=args.codex_bin,
        grok_bin=args.grok_bin,
        response_schema_mode=args.response_schema_mode,
        allow_remote=args.allow_remote,
        resume=args.resume,
        dry_run=args.dry_run,
        timeout=args.timeout,
        artifact_id=args.artifact_id,
        judge_id=args.judge_id,
        strict_ai=args.strict_ai,
        allow_unattested_reasoning=args.allow_unattested_reasoning,
        upgrade_legacy_normalization=args.upgrade_legacy_normalization,
        attempt_lifecycle_policy=args.attempt_lifecycle_policy,
        selector_policy=args.selector_policy,
        verdict_admission_policy=args.verdict_admission_policy,
        coverage_threshold_policy=args.coverage_threshold_policy,
        quote_source_guidance=getattr(args, "clarify_quote_sources", None),
    )
    write_data(None, summary, fmt="json")
    return 0


def _cmd_reconcile_attempt(args: argparse.Namespace) -> int:
    summary = runner.reconcile_attempt(
        args.output_dir,
        batch_number=args.batch,
        attempt_number=args.attempt,
        count_as=args.count_as,
    )
    write_data(None, summary, fmt="json")
    return 0


def _cmd_longform(args: argparse.Namespace) -> int:
    if args.upgrade_legacy_normalization and not args.resume:
        raise HBQError("--upgrade-legacy-normalization requires --resume")
    driving_prompt = args.driving_prompt
    if args.driving_prompt_file:
        driving_prompt = Path(args.driving_prompt_file).read_text(encoding="utf-8-sig")
    summary = run_longform_judge(
        artifact_path=args.artifact,
        brief_paths=args.brief,
        output_dir=args.output_dir,
        provider=args.provider,
        model=args.model,
        registry=args.registry,
        bundles=args.bundles,
        artifact_kind=args.artifact_kind,
        declared_scope=args.declared_scope,
        completion_status=args.completion_status,
        artifact_id=args.artifact_id,
        driving_prompt=driving_prompt,
        bundle_id=args.bundle_id,
        module_ids=args.module_id,
        task_contract_path=args.task_contract,
        weight_profile=_load_weight_profile(args.weight_profile),
        local_weight_profile=_load_weight_profile(args.local_weight_profile),
        hierarchical_score_profile=_load_hierarchical_score_profile(
            args.hierarchical_score_profile
        ),
        local_bundle_id=args.local_bundle_id,
        route_sample_char_limit=args.route_sample_char_limit,
        local_sample_limit=args.local_sample_limit,
        frozen_sample_ordinals=args.frozen_sample_ordinal,
        binary_workers=args.binary_workers,
        batch_size=args.batch_size,
        batch_attempts=args.batch_attempts,
        base_url=args.base_url,
        api_key_env=args.api_key_env,
        temperature=args.temperature,
        allow_model_mismatch=args.allow_model_mismatch,
        openai_structured_outputs=args.openai_structured_outputs,
        structured_reasoning=args.structured_reasoning,
        judge_reasoning=args.judge_reasoning,
        codex_bin=args.codex_bin,
        grok_bin=args.grok_bin,
        allow_remote=args.allow_remote,
        resume=args.resume,
        dry_run=args.dry_run,
        plan_only=args.plan_only,
        timeout=args.timeout,
        strict_ai=args.strict_ai,
        allow_unattested_reasoning=args.allow_unattested_reasoning,
        upgrade_legacy_normalization=args.upgrade_legacy_normalization,
        attempt_lifecycle_policy=args.attempt_lifecycle_policy,
        selector_policy=args.selector_policy,
        verdict_admission_policy=args.verdict_admission_policy,
        segmentation_version=args.segmentation_version,
        codex_receipt_policy=args.codex_receipt_policy,
        codex_model_catalog_path=args.codex_model_catalog,
    )
    report_path = Path(args.output_dir) / "report.json"
    if args.html_report and report_path.is_file():
        report = load_data(report_path)
        if not isinstance(report, dict):
            raise HBQError("Completed long-form workflow did not produce an object report")
        write_workflow_html_exports(report, Path(args.output_dir))
    write_data(None, summary, fmt="json")
    return 0


def _cmd_batch(args: argparse.Namespace) -> int:
    summary = run_longform_batch(
        args.manifest,
        registry=args.registry,
        bundles=args.bundles,
        allow_remote=args.allow_remote,
        resume=args.resume,
        accept_reviewed=args.accept_reviewed,
    )
    write_data(None, summary, fmt="json")
    return 0


def build_parser() -> argparse.ArgumentParser:
    root = book_root()
    parser = argparse.ArgumentParser(
        prog="cwr",
        description="HBQ-RS creative-writing rubrics: compile, run, score, export, and render judge prompts.",
    )
    parser.add_argument("--registry", default=str(registry_path()), help="module registry JSON/JSONL/YAML")
    parser.add_argument("--bundles", default=str(bundles_path()), help="bundle collection JSON/JSONL/YAML")
    parser.add_argument("--version", action="version", version=f"creative-writing-rubrics {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate", help="validate registry and bundles")
    validate.add_argument("--module-schema", default=str(schema_dir() / "hbq_rubric.schema.json"))
    validate.add_argument("--bundle-schema", default=str(schema_dir() / "hbq_bundle.schema.json"))
    validate.add_argument("-o", "--output")
    validate.add_argument("--format", choices=["json", "yaml"], default="json")
    validate.add_argument("--selector-policy", choices=POLICIES, default=UNIQUE_EXACT)
    validate.set_defaults(func=_cmd_validate)

    compile_parser = subparsers.add_parser("compile", help="compile one bundle into a flat judge packet")
    compile_parser.add_argument("bundle_id")
    compile_parser.add_argument("--task-contract", help="frozen task-contract JSON/YAML")
    compile_parser.add_argument("--weight-profile", help="strict scoring-weight profile JSON/YAML")
    compile_parser.add_argument("-o", "--output")
    compile_parser.add_argument("--format", choices=["json", "yaml"], default="json")
    compile_parser.add_argument("--selector-policy", choices=POLICIES, default=UNIQUE_EXACT)
    compile_parser.set_defaults(func=_cmd_compile)

    score = subparsers.add_parser("score", help="aggregate verdicts under one bundle")
    score.add_argument("bundle_id")
    score.add_argument("verdicts", help="verdict JSON/JSONL/YAML")
    score.add_argument("--artifact-id")
    score.add_argument("--task-contract", help="same frozen task contract used during judging")
    score.add_argument("--weight-profile", help="strict scoring-weight profile JSON/YAML")
    score.add_argument(
        "--verdict-input-policy", choices=("historical_v1", *STRICT_INPUT_POLICIES),
        default="historical_v1",
        help="opt in to unique keys and finite JSON-compatible verdict-file values",
    )
    score.add_argument(
        "--auxiliary-input-policy", choices=("historical_v1", *STRICT_INPUT_POLICIES),
        default="historical_v1",
        help="opt in to strict task-contract and weight-profile file parsing",
    )
    score.add_argument(
        "--admission-policy",
        choices=IMPORT_ADMISSION_POLICIES,
        default="historical_permissive_v1",
        help="strict_import_v7 adds validation of task-contract v2 absence gate applicability to v6 definition and declared-evidence checks; "
        "default preserves historical replay",
    )
    score.add_argument("--selector-policy", choices=POLICIES,
                       help="opt in to a bundle selector policy and record it in the score report")
    score.add_argument(
        "--report-version",
        type=int,
        choices=(1, 2),
        default=2,
        help="score report contract to emit (default: 2; use 1 to reconstruct score.json semantics)",
    )
    score.add_argument("--coverage-threshold-policy", choices=coverage_boundary.POLICIES,
                       default=coverage_boundary.HISTORICAL, help="opt in to exact decimal coverage comparison")
    score.add_argument("-o", "--output")
    score.add_argument("--format", choices=["json", "yaml"], default="json")
    score.set_defaults(func=_cmd_score)

    list_parser = subparsers.add_parser("list", help="list available modules or bundles")
    list_parser.add_argument("what", choices=["modules", "bundles"])
    list_parser.add_argument("-o", "--output")
    list_parser.add_argument("--format", choices=["json", "yaml"], default="json")
    list_parser.set_defaults(func=_cmd_list)

    show = subparsers.add_parser("show", help="show one module or bundle")
    show.add_argument("identifier")
    show.add_argument("-o", "--output")
    show.add_argument("--format", choices=["json", "yaml"], default="json")
    show.set_defaults(func=_cmd_show)

    export = subparsers.add_parser("export", help="export flattened questions as JSONL")
    export.add_argument("what", choices=["questions"])
    export.add_argument("--bundle", dest="bundle_id", help="limit export to one compiled bundle")
    export.add_argument("--selector-policy", choices=POLICIES, default=UNIQUE_EXACT, help="selector policy when exporting a compiled bundle")
    export.add_argument("-o", "--output")
    export.set_defaults(func=_cmd_export)

    render = subparsers.add_parser(
        "render-judge",
        help="render the exact current judge prompt, with optional artifact, contexts, and task contract",
    )
    render.add_argument("--bundle", dest="bundle_id", required=True)
    render.add_argument("--selector-policy", choices=POLICIES, default=UNIQUE_EXACT)
    render.add_argument("--artifact", help="path to the draft or other artifact text")
    render.add_argument("--artifact-id", help="artifact ID; defaults to the artifact filename stem")
    render.add_argument("--context", action="append", default=[], help="additional UTF-8 context file; repeatable")
    render.add_argument("--strict-ai", action="store_true", help="include the AI-artifact judge prefix")
    render.add_argument("--clarify-quote-sources", action="store_true", help="use versioned exact-quote source guidance")
    render.add_argument("--provider", choices=["openai", "codex", "grok", "nous"])
    render.add_argument("--model", help="provider model; needed for provider-specific prompt rendering")
    render_selection = render.add_mutually_exclusive_group()
    render_selection.add_argument("--question-id", help="render a single leaf instead of the full bundle")
    render_selection.add_argument("--question-ids", nargs="+", help="render selected leaves together in bundle order")
    render.add_argument("--task-contract", help="frozen task-contract JSON/YAML")
    render.add_argument(
        "--scope-compatibility-override",
        help="reviewed v1 JSON compatibility decision bound to this task contract and bundle",
    )
    render.add_argument("-o", "--output")
    render.set_defaults(func=_cmd_render_judge)

    pack = subparsers.add_parser("pack", help="rebuild aggregate JSON/YAML/JSONL from per-file YAML")
    pack.add_argument("--root", default=str(root))
    pack.add_argument("-o", "--output")
    pack.add_argument("--format", choices=["json", "yaml"], default="json")
    pack.set_defaults(func=_cmd_pack)

    configure = subparsers.add_parser(
        "configure",
        help="write an optional self-contained local workflow setup page",
    )
    configure.add_argument("-o", "--output", required=True, help="HTML output path")
    configure.add_argument("--title", default="HBQ-RS long-form workflow setup")
    configure.set_defaults(func=_cmd_configure)

    weight_profile = subparsers.add_parser(
        "init-weight-profile",
        help="write every effective scoring weight for one bundle as editable JSON/YAML",
    )
    weight_profile.add_argument("bundle_id")
    weight_profile.add_argument("-o", "--output", required=True)
    weight_profile.add_argument("--profile-id", default="custom")
    weight_profile.add_argument("--format", choices=["json", "yaml"], default="json")
    weight_profile.set_defaults(func=_cmd_init_weight_profile)

    status = subparsers.add_parser(
        "status",
        help="render an optional local progress page from durable workflow checkpoints",
    )
    status.add_argument("output_dir", help="long-form workflow directory")
    status.add_argument("-o", "--output", help="HTML path; defaults to OUTPUT_DIR/status.html")
    status.add_argument(
        "--watch",
        action="store_true",
        help="keep regenerating the page until report.json is complete",
    )
    status.add_argument("--interval", type=int, choices=range(1, 61), default=3)
    status.set_defaults(func=_cmd_status)

    configure_weights = subparsers.add_parser(
        "configure-weights",
        help="write an optional offline editor for every scoring weight in one bundle",
    )
    configure_weights.add_argument("bundle_id")
    configure_weights.add_argument("-o", "--output", required=True)
    configure_weights.add_argument("--title", default="HBQ-RS scoring weights")
    configure_weights.set_defaults(func=_cmd_configure_weights)

    profile = subparsers.add_parser(
        "init-score-profile",
        help="create a strict, manuscript-bound starter profile for an optional composite score",
    )
    profile.add_argument("artifact", help="UTF-8 long-form text whose unit IDs the profile will bind")
    profile.add_argument("-o", "--output", required=True, help="profile JSON path")
    profile.add_argument("--profile-id", default="balanced-70-30")
    profile.add_argument(
        "--segmentation-version", type=int, choices=[6, 7, 8, 9, 10], default=6,
        help="use the same segmentation version as the intended long-form run",
    )
    profile.add_argument("--global-weight", type=float, default=7.0)
    profile.add_argument("--local-weight", type=float, default=3.0)
    profile.add_argument(
        "--local-reducer",
        choices=["weighted_mean", "weakest_unit", "trim_one_per_tail"],
        default="weighted_mean",
    )
    profile.add_argument(
        "--unfinished-unit-ordinal",
        action="append",
        type=int,
        default=[],
        help="mark an unfinished source unit; repeatable, with one shared modifier",
    )
    profile.add_argument("--unfinished-unit-weight", type=float, default=0.5)
    profile.add_argument(
        "--prologue-epilogue-weight",
        type=float,
        help="shared modifier for units deterministically headed Prologue or Epilogue",
    )
    profile.set_defaults(func=_cmd_init_score_profile)

    report = subparsers.add_parser(
        "render-report", help="render a strict long-form report as self-contained offline HTML"
    )
    report.add_argument("report", help="long-form report JSON/YAML")
    report.add_argument("-o", "--output", required=True, help="HTML output path")
    report.add_argument("--scorecard", action="store_true", help="render only the embeddable scorecard")
    report.add_argument(
        "--card-layout", choices=["summary", "compact", "minimal"], default="summary"
    )
    report.add_argument("--title", default="HBQ-RS long-form evaluation")
    report.set_defaults(func=_cmd_render_report)

    readiness = subparsers.add_parser(
        "workflow-readiness", help="show saved scorer readiness separately from control gates"
    )
    readiness.add_argument("output_dir", help="completed long-form workflow directory")
    readiness.add_argument(
        "--input-policy", choices=("historical_v1", *STRICT_INPUT_POLICIES), default="historical_v1",
        help="opt in to unique keys and finite values in saved report and score JSON",
    )
    readiness.set_defaults(func=_cmd_workflow_readiness)

    batch = subparsers.add_parser(
        "batch",
        help="route and grade multiple long-form samples from a strict manifest",
    )
    batch.add_argument("manifest", help="batch manifest JSON/YAML")
    batch.add_argument("--allow-remote", action="store_true")
    batch.add_argument("--resume", action="store_true")
    batch.add_argument(
        "--accept-reviewed",
        action="store_true",
        help="grade review-policy jobs from their persisted, accepted plans",
    )
    batch.set_defaults(func=_cmd_batch)

    judge = subparsers.add_parser(
        "judge",
        help="run a bundle through an OpenAI-compatible endpoint, Codex CLI, Grok Build CLI, or Nous bridge, then score it",
    )
    judge.add_argument("artifact", help="UTF-8 text artifact to evaluate")
    judge.add_argument("--bundle", dest="bundle_id", required=True)
    judge.add_argument("--provider", choices=["openai", "codex", "grok", "nous"], required=True)
    judge.add_argument("--model", required=True)
    judge.add_argument("--output-dir", required=True, help="new run directory, or an existing run with --resume")
    judge.add_argument("--context", action="append", default=[], help="additional UTF-8 brief/canon file; repeatable")
    judge.add_argument("--task-contract", help="frozen task contract with weighted goals and binding requirements")
    judge.add_argument(
        "--scope-compatibility-override",
        help="reviewed v1 JSON compatibility decision bound to this task contract and bundle",
    )
    judge.add_argument("--weight-profile", help="strict scoring-weight profile JSON/YAML")
    judge.add_argument("--selector-policy", choices=POLICIES, default=None, help="new runs reject duplicate definitions; resume preserves the recorded policy")
    judge.add_argument("--verdict-admission-policy", choices=(runner.VERDICT_ADMISSION_POLICY,),
                       help="opt into strict import checks on live verdicts; requires terminal_sidecar_v1")
    judge.add_argument("--coverage-threshold-policy", choices=coverage_boundary.POLICIES, default=None,
                       help="opt-in exact decimal coverage; resume preserves its recorded policy")
    judge.add_argument("--question-id", action="append", default=[], help="limit to a selected leaf; repeatable")
    judge.add_argument("--batch-size", type=int, default=12)
    judge.add_argument("--response-schema-mode", choices=["batch_question_ids_v1"], help="opt in to an exact per-batch question-ID response schema")
    judge.add_argument(
        "--batch-attempts",
        type=int,
        default=3,
        help="maximum cumulative provider attempts per batch; new-policy retries include validation feedback",
    )
    judge.add_argument("--base-url", default="http://127.0.0.1:8000/v1")
    judge.add_argument("--api-key-env", default="OPENAI_API_KEY")
    judge.add_argument("--temperature", type=float)
    judge.add_argument("--allow-model-mismatch", action="store_true")
    judge.add_argument("--reasoning", choices=["low", "medium", "high", "xhigh", "max"], default="medium")
    judge.add_argument("--codex-bin", default="codex")
    judge.add_argument("--grok-bin", default="grok")
    judge.add_argument(
        "--allow-unattested-reasoning",
        action="store_true",
        help="allow provisional Grok/Nous results when the provider does not attest reasoning effort",
    )
    judge.add_argument("--allow-remote", action="store_true")
    judge.add_argument("--resume", action="store_true")
    judge.add_argument(
        "--upgrade-legacy-normalization",
        action="store_true",
        help="on --resume only, upgrade legacy rejected evidence normalization with an immutable audit sidecar",
    )
    judge.add_argument(
        "--attempt-lifecycle-policy",
        choices=[runner.ATTEMPT_LIFECYCLE_POLICY],
        help="fresh opt-in terminal attempt sidecars; an unresolved start never auto-resends",
    )
    judge.add_argument("--dry-run", action="store_true")
    judge.add_argument("--timeout", type=float, default=600.0)
    judge.add_argument("--artifact-id")
    judge.add_argument("--judge-id")
    judge.add_argument("--strict-ai", action="store_true", help="apply the stricter AI-output judge prefix")
    judge.add_argument("--clarify-quote-sources", action="store_const", const=True, default=None, help="use versioned exact-quote source guidance")
    judge.set_defaults(func=_cmd_judge)

    reconcile = subparsers.add_parser(
        "reconcile-attempt",
        help="terminally account for one unresolved terminal-sidecar attempt without a provider call",
    )
    reconcile.add_argument("--output-dir", required=True)
    reconcile.add_argument("--batch", type=int, required=True)
    reconcile.add_argument("--attempt", type=int, required=True)
    reconcile.add_argument("--count-as", choices=["retryable", "nonretryable"], required=True)
    reconcile.set_defaults(func=_cmd_reconcile_attempt)

    longform = subparsers.add_parser(
        "longform",
        help="route, map, judge, and report on a long-form text with resumable provider calls",
    )
    longform.add_argument("artifact", help="UTF-8 long-form text to evaluate")
    longform.add_argument("--brief", action="append", default=[], help="author brief or notes; repeatable")
    driving_prompt = longform.add_mutually_exclusive_group()
    driving_prompt.add_argument(
        "--driving-prompt", default="", help="prompt that originally drove the artifact"
    )
    driving_prompt.add_argument(
        "--driving-prompt-file",
        help="UTF-8 file containing the human, competition, workshop, or model prompt",
    )
    longform.add_argument("--artifact-kind", default="prose_fiction")
    longform.add_argument("--scope", dest="declared_scope", default="manuscript")
    completion = longform.add_mutually_exclusive_group()
    completion.add_argument(
        "--completion-status",
        choices=["complete", "work_in_progress", "excerpt", "unknown"],
        default="work_in_progress",
        help="declared completion state; defaults to work_in_progress",
    )
    completion.add_argument(
        "--wip",
        dest="completion_status",
        action="store_const",
        const="work_in_progress",
        help="explicit work-in-progress mode; completion-only criteria are not treated as failures",
    )
    longform.add_argument("--artifact-id")
    longform.add_argument(
        "--bundle",
        dest="bundle_id",
        help="freeze one complete bundle instead of automatic bundle/module selection",
    )
    longform.add_argument(
        "--module",
        dest="module_id",
        action="append",
        default=[],
        help="with --bundle, freeze one selected in-bundle module; repeatable",
    )
    longform.add_argument(
        "--task-contract",
        help="freeze a validated task contract instead of using the route model's contract",
    )
    longform.add_argument(
        "--hierarchical-score-profile",
        help="optional JSON/YAML policy for a separate global-plus-local headline score",
    )
    longform.add_argument(
        "--weight-profile",
        help="optional scoring-weight profile for the whole-work bundle",
    )
    longform.add_argument(
        "--local-weight-profile",
        help="optional scoring-weight profile for the local unit bundle",
    )
    longform.add_argument("--local-bundle", dest="local_bundle_id")
    longform.add_argument("--route-sample-chars", dest="route_sample_char_limit", type=int, default=12000)
    longform.add_argument(
        "--local-sample-limit",
        type=int,
        default=None,
        help="explicitly sample at most this many local units; omitted means evaluate every unit",
    )
    longform.add_argument(
        "--frozen-sample-ordinal",
        action="append",
        type=int,
        default=[],
        help="score this unit ordinal locally; repeat to compare the same units across drafts",
    )
    longform.add_argument(
        "--binary-workers",
        type=int,
        default=1,
        help="bounded parallel workers for global and local binary passes; does not reduce coverage",
    )
    longform.add_argument("--provider", choices=["openai", "codex", "grok", "nous"], required=True)
    longform.add_argument("--model", required=True)
    longform.add_argument("--output-dir", required=True, help="new workflow directory, or existing with --resume")
    longform.add_argument("--batch-size", type=int, default=12)
    longform.add_argument(
        "--batch-attempts",
        type=int,
        default=3,
        help="maximum cumulative provider attempts per binary batch; new-policy retries include validation feedback",
    )
    longform.add_argument("--base-url", default="http://127.0.0.1:8000/v1")
    longform.add_argument("--api-key-env", default="OPENAI_API_KEY")
    longform.add_argument("--temperature", type=float)
    longform.add_argument("--allow-model-mismatch", action="store_true")
    longform.add_argument(
        "--openai-structured-outputs",
        action="store_true",
        help="request strict JSON Schema output from an endpoint that supports OpenAI Structured Outputs",
    )
    longform.add_argument(
        "--structured-reasoning",
        choices=["low", "medium", "high", "xhigh", "max"],
        default="high",
        help="Codex reasoning for route, map, and synthesis passes",
    )
    longform.add_argument(
        "--judge-reasoning",
        choices=["low", "medium", "high", "xhigh", "max"],
        default="medium",
        help="Codex reasoning for binary rubric batches",
    )
    longform.add_argument("--codex-bin", default="codex")
    longform.add_argument("--grok-bin", default="grok")
    longform.add_argument(
        "--allow-unattested-reasoning",
        action="store_true",
        help="allow provisional Grok/Nous results when the provider does not attest reasoning effort",
    )
    longform.add_argument("--allow-remote", action="store_true")
    longform.add_argument("--resume", action="store_true")
    longform.add_argument("--selector-policy", choices=POLICIES, default=None, help="new workflows reject duplicate definitions; resume preserves the recorded policy")
    longform.add_argument("--verdict-admission-policy", choices=(runner.VERDICT_ADMISSION_POLICY,),
                          help="opt into strict binary verdicts; requires terminal sidecars, one attempt and one worker")
    longform.add_argument(
        "--upgrade-legacy-normalization",
        action="store_true",
        help="on --resume only, upgrade legacy binary evidence normalization with immutable audit sidecars",
    )
    longform.add_argument(
        "--attempt-lifecycle-policy",
        choices=[runner.ATTEMPT_LIFECYCLE_POLICY],
        help="fresh opt-in terminal attempt sidecars for every long-form binary scope",
    )
    longform.add_argument("--segmentation-version", type=int, choices=[6, 7, 8, 9, 10], default=None, help="6: standard headings; 7: chapter-only boundaries; 8: also detect standalone Roman chapters; 9: attach recognized parent introductions to first chapters; 10: also attach numbered volumes; resume retains its recorded version")
    longform.add_argument("--codex-receipt-policy", choices=["codex_native_rollout_agents_observed_v8"], help="opt in to the qualified native tools-off receipt for every long-form pass")
    longform.add_argument("--codex-model-catalog", help="path to the exact qualified tools-off Sol catalog")
    longform.add_argument("--dry-run", action="store_true")
    longform.add_argument(
        "--plan-only",
        action="store_true",
        help="run only automatic route/module planning; inspect plan.json before resuming",
    )
    longform.add_argument("--timeout", type=float, default=600.0)
    longform.add_argument("--strict-ai", action="store_true", help="apply the stricter AI-output judge prefix")
    longform.add_argument(
        "--html-report",
        action="store_true",
        help="on completion, also write self-contained report.html and scorecard.html",
    )
    longform.set_defaults(func=_cmd_longform)
    form_check = subparsers.add_parser("check-form", help="check selected literal fixed-form structure locally")
    form_check.add_argument("--form", required=True, help="villanelle or sestina")
    form_check.add_argument("--convention", required=True, help="exact convention identifier")
    form_check.add_argument("--text", action="store_true", help="read plain text with stanzas separated by empty lines")
    form_check.add_argument("stanzas", help="JSON array of stanza arrays, or - for stdin")
    form_check.set_defaults(func=_cmd_check_form)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except HBQError as exc:
        parser.error(str(exc))
    return 2
