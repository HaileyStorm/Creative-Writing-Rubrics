"""Offline verifier for completed binary HBQ runs bound to frozen inputs."""

from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from jsonschema import Draft202012Validator

from . import core, coverage_boundary, runner, scoring_v2
from .runner_v2 import _canonical_projection
from .strict_input import _check_tree, _reject_constant, _unique_object, load_structured_input
from .weights import materialize_weight_profile


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object,
                           parse_constant=_reject_constant)
        _check_tree(value, set(), set())
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        raise core.HBQError(f"Invalid verifier JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise core.HBQError(f"Verifier JSON must be an object: {path}")
    return value


def _score_json(path: Path) -> dict[str, Any]:
    """Read locally generated score JSON without ambiguous object keys."""
    value, _ = load_structured_input(path)
    if not isinstance(value, dict):
        raise core.HBQError(f"Verifier score JSON must be an object: {path}")
    return value


def _verdicts_jsonl(path: Path) -> list[dict[str, Any]]:
    """Read saved verdicts without allowing ambiguous object keys."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        records = [json.loads(line, object_pairs_hook=_unique_object) for line in lines if line.strip()]
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        raise core.HBQError(f"Invalid verifier verdict JSONL: {path}") from exc
    return core._normalize_verdict_records(records)


def _bound_file(value: Any, *, label: str) -> Path:
    if not isinstance(value, Mapping):
        raise core.HBQError(f"Frozen {label} binding is missing")
    path, size, digest = value.get("path"), value.get("bytes"), value.get("sha256")
    if not isinstance(path, str) or not isinstance(size, int) or isinstance(size, bool) or not isinstance(digest, str):
        raise core.HBQError(f"Frozen {label} binding is malformed")
    resolved = Path(path).resolve()
    if not resolved.is_file() or resolved.stat().st_size != size or _sha256(resolved) != digest:
        raise core.HBQError(f"Frozen {label} bytes drifted")
    return resolved


def _schema_errors(report: Mapping[str, Any], schema_path: Path) -> None:
    errors = list(Draft202012Validator(_json(schema_path)).iter_errors(report))
    if errors:
        raise core.HBQError(f"Score report violates {schema_path.name}: {errors[0].message}")


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _json_equivalent(left: Any, right: Any) -> bool:
    """Compare JSON values without treating booleans as numeric 0 or 1.

    JSON integers and floats retain their historical numeric equality.
    """
    if isinstance(left, bool) or isinstance(right, bool):
        return type(left) is bool and type(right) is bool and left == right
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(
            _json_equivalent(left[key], right[key]) for key in left
        )
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(
            _json_equivalent(a, b) for a, b in zip(left, right)
        )
    return left == right


def _manifest_record(path: Path) -> dict[str, Any]:
    return runner._manifest_inputs([runner._read_text_record(path)])[0]


def _execution(frozen: Mapping[str, Any]) -> dict[str, Any]:
    value = frozen.get("execution")
    required = {"artifact_id", "bundle_id", "batch_size", "batch_attempts", "strict_ai", "provider", "model", "reasoning", "codex_bin"}
    optional = {"attempt_lifecycle_policy", "response_schema_mode", "response_json_policy", "selector_policy", "prompt_rendering_version", "verdict_admission_policy", "coverage_threshold"}
    if not isinstance(value, Mapping) or not required <= set(value) or not set(value) <= required | optional:
        raise core.HBQError("Frozen execution contract is malformed")
    if not isinstance(value["artifact_id"], str) or not value["artifact_id"] or not isinstance(value["bundle_id"], str) or not value["bundle_id"]:
        raise core.HBQError("Frozen execution identity is malformed")
    if not isinstance(value["batch_size"], int) or isinstance(value["batch_size"], bool) or value["batch_size"] < 1:
        raise core.HBQError("Frozen batch size is malformed")
    if not isinstance(value["batch_attempts"], int) or isinstance(value["batch_attempts"], bool) or value["batch_attempts"] < 1:
        raise core.HBQError("Frozen retry policy is malformed")
    if not isinstance(value["strict_ai"], bool) or value["provider"] != "codex" or not all(isinstance(value[key], str) and value[key] for key in ("model", "reasoning", "codex_bin")):
        raise core.HBQError("Frozen provider execution contract is malformed")
    if "coverage_threshold" in value and value["coverage_threshold"] != coverage_boundary.binding():
        raise core.HBQError("Frozen coverage threshold binding is malformed or its implementation changed")
    if "attempt_lifecycle_policy" in value and value["attempt_lifecycle_policy"] != runner.ATTEMPT_LIFECYCLE_POLICY:
        raise core.HBQError("Frozen attempt lifecycle policy is malformed")
    if "response_schema_mode" in value and value["response_schema_mode"] != "batch_question_ids_v1":
        raise core.HBQError("Frozen response schema mode is malformed")
    if "response_json_policy" in value and value["response_json_policy"] not in (runner.RESPONSE_JSON_UNIQUE_KEYS_POLICY, runner.RESPONSE_JSON_FINITE_POLICY):
        raise core.HBQError("Frozen response JSON policy is malformed")
    if "verdict_admission_policy" in value and (
        value["verdict_admission_policy"] != runner.VERDICT_ADMISSION_POLICY
        or value.get("attempt_lifecycle_policy") != runner.ATTEMPT_LIFECYCLE_POLICY
    ):
        raise core.HBQError("Frozen verdict admission configuration is malformed")
    if "prompt_rendering_version" in value and (type(value["prompt_rendering_version"]) is not int or value["prompt_rendering_version"] not in {runner.LEGACY_PROMPT_RENDERING_VERSION, *runner.MODERN_PROMPT_RENDERING_VERSIONS}):
        raise core.HBQError("Frozen prompt rendering version is malformed")
    if "selector_policy" in value:
        from .selector_integrity import POLICIES
        if not isinstance(value["selector_policy"], str) or value["selector_policy"] not in POLICIES:
            raise core.HBQError("Frozen selector policy is malformed")
    return dict(value)


def _bound_files(value: Any, *, label: str, allow_empty: bool = False) -> list[Path]:
    if not isinstance(value, list) or (not value and not allow_empty):
        raise core.HBQError(f"Frozen {label} bindings are missing")
    return [_bound_file(item, label=label) for item in value]


def _configuration(
    *,
    execution: Mapping[str, Any],
    artifact: Path,
    contexts: Sequence[Path],
    task_contract: Path | None,
    prompts: Sequence[Path],
    response_schema: Path,
    modules: Sequence[dict[str, Any]],
    bundle: Mapping[str, Any],
    weight_audit: Mapping[str, Any],
    questions: Sequence[Mapping[str, Any]],
    compiled: Mapping[str, Any],
    prompt_rendering_version: int,
    scope_compatibility: Mapping[str, Any] | None,
) -> dict[str, Any]:
    task: Mapping[str, Any] | None = None
    task_record = _manifest_record(task_contract) if task_contract is not None else None
    if task_record is not None:
        task = core.load_data(task_contract)
        if not isinstance(task, Mapping) or task.get("artifact_id") != execution["artifact_id"]:
            raise core.HBQError("Frozen task contract does not bind the artifact identity")
        task_record["contract_id"] = task.get("contract_id")
    prompt_records = [runner._read_text_record(path) for path in prompts]
    expected_prompt_names = ["JUDGE_PREFIX.md", "BINARY_EVALUATION_PROMPT.md"] if execution["strict_ai"] else ["BINARY_EVALUATION_PROMPT.md"]
    if [path.name for path in prompts] != expected_prompt_names:
        raise core.HBQError("Frozen prompt bindings do not match the strict execution contract")
    binary_prompt = "\n\n".join(str(item["text"]).strip() for item in prompt_records)
    task_context = (
        runner._task_contract_judge_context(task)
        if task is not None and prompt_rendering_version in runner.MODERN_PROMPT_RENDERING_VERSIONS
        else None
    )
    configuration = {
        "artifact": _manifest_record(artifact),
        "contexts": [_manifest_record(path) for path in contexts],
        "task_contract": task_record,
        "weight_profile": dict(weight_audit),
        "bundle_id": execution["bundle_id"],
        "bundle_version": bundle.get("version"),
        "question_ids": [str(item["question"]["id"]) for item in questions],
        "provider": "codex",
        "model": execution["model"],
        "endpoint": None,
        "api_key_env": None,
        "temperature": None,
        "allow_model_mismatch": None,
        "reasoning": execution["reasoning"],
        "codex_bin": execution["codex_bin"],
        "batch_size": execution["batch_size"],
        "retry_policy": {"batch_attempts": execution["batch_attempts"]},
        "retry_semantics": "cumulative_batch_attempts_v1",
        "evidence_normalization_policy": runner.EVIDENCE_NORMALIZATION_POLICY,
        "validation_feedback_policy": runner.VALIDATION_FEEDBACK_POLICY,
        "artifact_id": execution["artifact_id"],
        "judge_id": f"codex:{execution['model']}",
        "strict_ai": execution["strict_ai"],
        "prompts": runner._manifest_inputs(prompt_records),
        "response_schema": _manifest_record(response_schema),
        "questions_sha256": hashlib.sha256(runner._json_bytes(runner._question_payload(questions))).hexdigest(),
        "compiled_bundle_sha256": hashlib.sha256(runner._json_bytes(compiled)).hexdigest(),
        "_binary_prompt": binary_prompt,
    }
    if "coverage_threshold" in execution:
        configuration["coverage_threshold"] = execution["coverage_threshold"]
    if "attempt_lifecycle_policy" in execution:
        configuration["attempt_lifecycle_policy"] = execution["attempt_lifecycle_policy"]
    if "selector_policy" in execution:
        configuration["selector_policy"] = execution["selector_policy"]
    if "response_json_policy" in execution:
        configuration["response_json_policy"] = execution["response_json_policy"]
    if "verdict_admission_policy" in execution:
        configuration["verdict_admission_policy"] = execution["verdict_admission_policy"]
    if "response_schema_mode" in execution:
        batch_schema_records, _ = runner._batch_schema_plan(
            configuration["question_ids"], execution["batch_size"]
        )
        configuration["response_schema_mode"] = execution["response_schema_mode"]
        configuration["batch_response_schemas"] = batch_schema_records
    if prompt_rendering_version in runner.PROFILE_PROMPT_RENDERING_VERSIONS:
        profile_context = runner._bundle_profile_judge_context(bundle, modules)
        if profile_context is None:
            raise core.HBQError("Profile-aware run requires a declared bundle profile")
        configuration["profile_judge_context"] = {
            "policy": "bound_bundle_profile_context_v1",
            "sha256": hashlib.sha256(runner._json_bytes(profile_context)).hexdigest(),
        }
    if prompt_rendering_version in runner.MODERN_PROMPT_RENDERING_VERSIONS:
        configuration.update(
            {
                "task_contract_judge_context": runner._task_contract_judge_context_record(task_context),
                "scope_compatibility": (
                    dict(scope_compatibility) if scope_compatibility is not None else None
                ),
                "prompt_rendering_version": prompt_rendering_version,
            }
        )
    return configuration


def _scope_compatibility(
    frozen: Mapping[str, Any],
    *,
    task: Mapping[str, Any] | None,
    task_contract_path: Path | None,
    artifact_id: str,
    bundle_id: str,
    registry_path: Path,
    bundles_path: Path,
    artifact_path: Path,
    context_paths: Sequence[Path],
    verdict_admission_policy: str | None = None,
) -> dict[str, Any] | None:
    if task is None:
        if (
            frozen.get("scope_compatibility_override") is not None
            or frozen.get("longform_scope_compatibility_proof") is not None
        ):
            raise core.HBQError("Frozen scope compatibility evidence requires a task contract")
        return None
    if task_contract_path is None:
        raise core.HBQError("Frozen task contract path is missing")
    longform_proof = frozen.get("longform_scope_compatibility_proof")
    if longform_proof is not None:
        if frozen.get("scope_compatibility_override") is not None:
            raise core.HBQError("Frozen scope compatibility evidence is ambiguous")
        if not isinstance(longform_proof, Mapping):
            raise core.HBQError("Frozen long-form scope compatibility proof is malformed")
        contract_record = _manifest_record(task_contract_path)
        contract_record["contract_id"] = task.get("contract_id")
        return runner._scope_compatibility(
            task_contract=task,
            task_contract_record=contract_record,
            artifact_id=artifact_id,
            bundle_id=bundle_id,
            scope_compatibility_override_path=None,
            longform_scope_compatibility_proof=longform_proof,
            artifact_path=artifact_path,
            registry_path=registry_path,
            bundles_path=bundles_path,
            context_paths=context_paths,
            verdict_admission_policy=verdict_admission_policy,
        )
    if frozen.get("scope_compatibility_override") is None:
        contract_record = _manifest_record(task_contract_path)
        contract_record["contract_id"] = task.get("contract_id")
        return runner._scope_compatibility(
            task_contract=task,
            task_contract_record=contract_record,
            artifact_id=artifact_id,
            bundle_id=bundle_id,
            scope_compatibility_override_path=None,
            longform_scope_compatibility_proof=None,
            bundles_path=bundles_path,
        )
    override_path = _bound_file(
        frozen.get("scope_compatibility_override"), label="scope compatibility override"
    )
    contract_record = _manifest_record(task_contract_path)
    contract_record["contract_id"] = task.get("contract_id")
    return runner._scope_compatibility_override(
        override_path,
        artifact_id=artifact_id,
        bundle_id=bundle_id,
        task_contract=task,
        task_contract_record=contract_record,
    )


def _require_current_artifacts(run_dir: Path) -> None:
    checkpoints = sorted((run_dir / "responses").glob("batch-[0-9][0-9][0-9][0-9].json"))
    if not checkpoints:
        raise core.HBQError("Run has no accepted current-format checkpoints")
    for path in [*checkpoints, *(run_dir / "responses" / "rejected").glob("batch-*/attempt-*.json")]:
        if _json(path).get("format_version") not in {4, 5}:
            raise core.HBQError(f"Fresh verifier rejects non-current checkpoint: {path.name}")


def _relative_commitment(run_dir: Path, path: Path) -> dict[str, Any]:
    try:
        relative = path.resolve().relative_to(run_dir.resolve()).as_posix()
    except ValueError as exc:
        raise core.HBQError("Verifier artifact path escapes the run") from exc
    return {"path": relative, "bytes": path.stat().st_size, "sha256": _sha256(path)}


def _provider_commitments(run_dir: Path, record: Mapping[str, Any]) -> list[dict[str, Any]]:
    runner._validate_provider_artifacts(run_dir, record)
    provider = record.get("provider")
    artifacts = provider.get("provider_artifacts") if isinstance(provider, Mapping) else None
    if artifacts is None:
        return []
    result: list[dict[str, Any]] = []
    for name, item in sorted(artifacts.items()):
        if not isinstance(item, Mapping):
            raise core.HBQError("Provider artifact commitment is malformed")
        result.append({"name": name, "artifact": dict(item)})
    return result


def _provider_sessions(run_dir: Path, *, expected: Mapping[str, str], checkpoint_paths: Sequence[Path]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    sessions: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    provider_artifacts: list[dict[str, Any]] = []
    for batch, checkpoint in enumerate(checkpoint_paths, start=1):
        record = _json(checkpoint)
        provider = record.get("provider")
        reported = provider.get("reported") if isinstance(provider, Mapping) else None
        if not isinstance(reported, Mapping) or any(reported.get(key) != value for key, value in expected.items()):
            raise core.HBQError(f"Checkpoint provider identity drifted: {checkpoint.name}")
        session = reported.get("session_id")
        if not isinstance(session, str) or not session.strip():
            raise core.HBQError(f"Checkpoint lacks a provider session: {checkpoint.name}")
        sessions.append({"batch": batch, "kind": "accepted", "session_id_sha256": hashlib.sha256(session.encode("utf-8")).hexdigest()})
        provider_artifacts.extend({"batch": batch, "kind": "accepted", **item} for item in _provider_commitments(run_dir, record))
        for path, rejected_record in runner._rejected_records(run_dir, batch):
            rejected.append(_relative_commitment(run_dir, path))
            if rejected_record.get("format_version") == 5 and rejected_record.get("stage") == "manual_reconcile":
                continue
            provider_artifacts.extend({"batch": batch, "kind": "rejected", **item} for item in _provider_commitments(run_dir, rejected_record))
            rejected_provider = rejected_record.get("provider")
            rejected_reported = rejected_provider.get("reported") if isinstance(rejected_provider, Mapping) else None
            if not isinstance(rejected_reported, Mapping) or any(rejected_reported.get(key) != value for key, value in expected.items()):
                raise core.HBQError(f"Rejected provider identity drifted: {path.name}")
            session = rejected_reported.get("session_id")
            if not isinstance(session, str) or not session.strip():
                raise core.HBQError(f"Rejected provider session is malformed: {path.name}")
            sessions.append({"batch": batch, "kind": "rejected", "session_id_sha256": hashlib.sha256(session.encode("utf-8")).hexdigest()})
    hashes = [item["session_id_sha256"] for item in sessions]
    if len(hashes) != len(set(hashes)):
        raise core.HBQError("Run reuses provider sessions across accepted or rejected attempts")
    return sessions, rejected, provider_artifacts


def verify_binary_run(run_dir: str | Path, frozen: Mapping[str, Any]) -> dict[str, Any]:
    """Verify a run directory exclusively from frozen inputs and raw artifacts."""

    directory = Path(run_dir).resolve()
    manifest = _json(directory / "run.json")
    manifest_format_version = manifest.get("format_version")
    if manifest_format_version not in {3, 4, 5}:
        raise core.HBQError("Fresh verifier requires a v3, v4, or v5 run manifest")
    execution = _execution(frozen)
    artifact = _bound_file(frozen.get("artifact"), label="artifact")
    registry = _bound_file(frozen.get("registry"), label="registry")
    bundles = _bound_file(frozen.get("bundles"), label="bundles")
    context_paths = _bound_files(frozen.get("contexts"), label="context", allow_empty=True)
    task_contract = frozen.get("task_contract")
    task_contract_path = _bound_file(task_contract, label="task contract") if task_contract is not None else None
    prompt_paths = _bound_files(frozen.get("prompts"), label="prompt")
    response_schema = _bound_file(frozen.get("response_schema"), label="response schema")
    expected_provider = frozen.get("provider")
    if not isinstance(expected_provider, Mapping) or set(expected_provider) != {"provider", "model", "reasoning_effort"} or not all(isinstance(value, str) and value for value in expected_provider.values()):
        raise core.HBQError("Frozen provider expectation is malformed")
    if dict(expected_provider) != {"provider": "openai", "model": execution["model"], "reasoning_effort": execution["reasoning"]}:
        raise core.HBQError("Frozen provider expectation diverges from the Codex execution contract")
    modules = core.load_modules(registry)
    bundle = core.resolve_bundle(core.load_bundles(bundles), execution["bundle_id"])
    from .selector_integrity import admit_bundle_selectors, HISTORICAL, resolve_selector_policy
    recorded_configuration = manifest.get("configuration")
    if not isinstance(recorded_configuration, Mapping):
        raise core.HBQError("Run manifest configuration is malformed")
    recorded_selector_policy, _ = resolve_selector_policy(None, recorded_configuration)
    if recorded_selector_policy != execution.get("selector_policy", HISTORICAL):
        raise core.HBQError("Frozen selector policy differs from recorded execution")
    admit_bundle_selectors(modules, bundle, recorded_selector_policy)
    frozen_weight_profile = frozen.get("weight_profile")
    materialized_modules, materialized_bundle, weight_audit = materialize_weight_profile(
        modules, bundle, frozen_weight_profile
    )
    task = core.load_data(task_contract_path) if task_contract_path is not None else None
    if task is not None and not isinstance(task, Mapping):
        raise core.HBQError("Frozen task contract must be an object")
    if task is None and (
        frozen.get("scope_compatibility_override") is not None
        or frozen.get("longform_scope_compatibility_proof") is not None
    ):
        raise core.HBQError("Frozen scope compatibility evidence requires a task contract")
    if task is not None:
        errors = sorted(
            Draft202012Validator(core.load_data(runner.schema_dir() / core.task_contract_schema_name(task))).iter_errors(task),
            key=lambda error: list(error.path),
        )
        if errors:
            raise core.HBQError(f"Frozen task contract violates its strict schema: {errors[0].message}")
    compiled = core.compile_bundle(materialized_modules, materialized_bundle, task_contract=task)
    role_order = {"hard_gate": 0, "domain": 1, "penalty": 2, "supplemental": 3}
    questions = sorted(core.compiled_questions(compiled), key=lambda item: role_order.get(str(item.get("role")), 99))
    recorded_configuration = manifest.get("configuration")
    if not isinstance(recorded_configuration, Mapping):
        raise core.HBQError("Run configuration is malformed")
    prompt_rendering_version = (
        recorded_configuration.get("prompt_rendering_version")
        if manifest_format_version in {4, 5}
        else runner.LEGACY_PROMPT_RENDERING_VERSION
    )
    if type(prompt_rendering_version) is not int or prompt_rendering_version not in {
        runner.LEGACY_PROMPT_RENDERING_VERSION, *runner.MODERN_PROMPT_RENDERING_VERSIONS,
    } or (manifest_format_version in {4, 5} and prompt_rendering_version == runner.LEGACY_PROMPT_RENDERING_VERSION):
        raise core.HBQError("Unsupported frozen prompt rendering version")
    if (prompt_rendering_version in runner.QUOTE_GUIDANCE_PROMPT_RENDERING_VERSIONS
            and execution.get("prompt_rendering_version") != prompt_rendering_version):
        raise core.HBQError("Frozen prompt rendering version does not bind the run")
    if ("prompt_rendering_version" in execution
            and execution["prompt_rendering_version"] != prompt_rendering_version):
        raise core.HBQError("Frozen prompt rendering version does not bind the run")
    scope_compatibility = (
        _scope_compatibility(
            frozen,
            task=task,
            task_contract_path=task_contract_path,
            artifact_id=execution["artifact_id"],
            bundle_id=execution["bundle_id"],
            registry_path=registry,
            bundles_path=bundles,
            artifact_path=artifact,
            context_paths=context_paths,
            verdict_admission_policy=execution.get("verdict_admission_policy"),
        )
        if manifest_format_version in {4, 5}
        else None
    )
    if scope_compatibility is not None and scope_compatibility.get("mode") == "longform_prevalidated_route":
        if scope_compatibility.get("verdict_admission_policy") is not None and execution["batch_attempts"] != 1:
            raise core.HBQError("Frozen strict long-form verdict admission requires one binary attempt")
        contract_questions = compiled.get("task_contract")
        actual_dynamic_ids = (
            [*contract_questions.get("weighted_goal_ids", []), *contract_questions.get("binding_requirement_ids", [])]
            if isinstance(contract_questions, Mapping)
            else []
        )
        if actual_dynamic_ids != scope_compatibility.get("selected_dynamic_question_ids"):
            raise core.HBQError("Long-form scope proof does not bind the exact selected dynamic task questions")
    expected_configuration = _configuration(execution=execution, artifact=artifact, contexts=context_paths, task_contract=task_contract_path, prompts=prompt_paths, response_schema=response_schema, modules=materialized_modules, bundle=materialized_bundle, weight_audit=weight_audit, questions=questions, compiled=compiled, prompt_rendering_version=prompt_rendering_version, scope_compatibility=scope_compatibility)
    binary_prompt = expected_configuration.pop("_binary_prompt")
    configuration = manifest.get("configuration")
    if not isinstance(configuration, Mapping) or manifest.get("config_sha256") != hashlib.sha256(runner._json_bytes(configuration)).hexdigest():
        raise core.HBQError("Run manifest configuration binding is invalid")
    if not _json_equivalent(dict(configuration), expected_configuration):
        raise core.HBQError("Run configuration does not independently match its frozen inputs")
    response_schema_mode = execution.get("response_schema_mode")
    if response_schema_mode is not None:
        if manifest.get("response_schema_initialization") != "complete":
            raise core.HBQError("Frozen batch response-schema initialization is incomplete")
        runner._validate_recorded_batch_schemas(directory)
    elif "response_schema_initialization" in manifest:
        raise core.HBQError("Legacy run has unexpected batch response-schema initialization")
    if configuration.get("question_ids") != [str(item["question"]["id"]) for item in questions]:
        raise core.HBQError("Run does not contain the complete nondiagnostic question set")
    if (directory / "diagnostic.json").exists():
        raise core.HBQError("Completed full run must not contain a diagnostic subset report")
    _require_current_artifacts(directory)
    lifecycle_policy = execution.get("attempt_lifecycle_policy")
    if (manifest_format_version == 5) != (lifecycle_policy == runner.ATTEMPT_LIFECYCLE_POLICY):
        raise core.HBQError("Frozen execution and run lifecycle versions diverge")
    if lifecycle_policy == runner.ATTEMPT_LIFECYCLE_POLICY:
        runner._validate_or_reconstruct_attempt_lifecycle(
            directory,
            config_sha256=str(manifest["config_sha256"]),
            batch_attempts=execution["batch_attempts"],
            reconstruct=False,
            strict_v5=True,
            require_durable=True,
        )
    checkpoint_paths = sorted((directory / "responses").glob("batch-[0-9][0-9][0-9][0-9].json"))
    expected_count = (len(questions) + execution["batch_size"] - 1) // execution["batch_size"]
    if len(checkpoint_paths) != expected_count:
        raise core.HBQError("Run checkpoint count does not match the complete frozen question set")
    # Match the runner's byte-preserving UTF-8-sig decoding: Path.read_text()
    # performs universal-newline conversion and can change judged content.
    artifact_text = runner._read_text_record(artifact)["text"]
    context_texts = [runner._read_text_record(path)["text"] for path in context_paths]
    prompt_commitments: list[dict[str, Any]] = []
    for batch, checkpoint in enumerate(checkpoint_paths, start=1):
        record = _json(checkpoint)
        start = (batch - 1) * execution["batch_size"]
        batch_questions = questions[start:start + execution["batch_size"]]
        expected_ids = [str(item["question"]["id"]) for item in batch_questions]
        prompt_path = checkpoint.with_suffix(".prompt.txt.gz")
        try:
            prompt = gzip.decompress(prompt_path.read_bytes()).decode("utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise core.HBQError(f"Cannot read exact frozen batch prompt: {prompt_path.name}") from exc
        expected_prompt = runner._render_prompt(
            binary_prompt=binary_prompt, artifact={"name": artifact.name, "text": artifact_text},
            contexts=[{"name": path.name, "text": text} for path, text in zip(context_paths, context_texts)],
            bundle_id=execution["bundle_id"], artifact_id=execution["artifact_id"], questions=batch_questions,
            task_contract_context=(
                runner._task_contract_judge_context(task)
                if task is not None and prompt_rendering_version != runner.LEGACY_PROMPT_RENDERING_VERSION else None
            ),
            profile_judge_context=(
                runner._bundle_profile_judge_context(materialized_bundle, materialized_modules)
                if prompt_rendering_version in runner.PROFILE_PROMPT_RENDERING_VERSIONS else None
            ),
            prompt_rendering_version=prompt_rendering_version,
        )
        if not _json_equivalent(record.get("batch"), batch) or record.get("question_ids") != expected_ids or prompt != expected_prompt:
            raise core.HBQError("Checkpoint does not bind the exact frozen batch slice and prompt bytes")
        prompt_commitments.append(_relative_commitment(directory, prompt_path))
    verdict_admission = (
        scoring_v2.prepare_import_admission(
            materialized_modules, materialized_bundle, artifact_id=execution["artifact_id"],
            task_contract=task, admission_policy=execution["verdict_admission_policy"],
        )
        if "verdict_admission_policy" in execution else None
    )
    verdicts, checkpoint_count, chain_head = runner._load_checkpoints(
        directory, artifact_text=artifact_text, context_texts=context_texts,
        batch_attempts=execution["batch_attempts"], normalization_policy=runner.EVIDENCE_NORMALIZATION_POLICY,
        response_json_policy=execution.get("response_json_policy", runner.RESPONSE_JSON_LEGACY_POLICY),
        **({"verdict_admission": verdict_admission} if verdict_admission is not None else {}),
    )
    persisted = _verdicts_jsonl(directory / "verdicts.jsonl")
    if not _json_equivalent(verdicts, persisted):
        raise core.HBQError("Checkpoint verdicts do not match verdicts.jsonl")
    coverage_policy = coverage_boundary.EXACT if "coverage_threshold" in execution else coverage_boundary.HISTORICAL
    parent = core.score_bundle(materialized_modules, materialized_bundle, persisted, artifact_id=execution["artifact_id"], task_contract=task)
    coverage_boundary.apply_policy(parent, materialized_modules, materialized_bundle, task_contract=task, policy=coverage_policy)
    parent["weight_profile"] = weight_audit
    score_path = directory / "score.json"
    if not _json_equivalent(_score_json(score_path), parent):
        raise core.HBQError("score.json does not match deterministic v1 recomputation")
    _schema_errors(parent, _bound_file(frozen.get("score_v1_schema"), label="v1 score schema"))
    descendant_path = directory / "score.v2.json"
    descendant = _score_json(descendant_path)
    expected_v2 = scoring_v2.score_bundle(materialized_modules, materialized_bundle, persisted, artifact_id=execution["artifact_id"], task_contract=task, coverage_threshold_policy=coverage_policy)
    expected_v2["weight_profile"] = weight_audit
    expected_v2["parent_score_sha256"] = _sha256(score_path)
    if not _json_equivalent(descendant, expected_v2) or not _json_equivalent(
        _canonical_projection(descendant), _canonical_projection(parent)
    ):
        raise core.HBQError("score.v2.json has invalid parent hash or canonical parity")
    _schema_errors(descendant, _bound_file(frozen.get("score_v2_schema"), label="v2 score schema"))
    sessions, rejected, provider_artifacts = _provider_sessions(directory, expected=dict(expected_provider), checkpoint_paths=checkpoint_paths)
    accepted_artifacts = []
    for checkpoint in checkpoint_paths:
        record = _json(checkpoint)
        response = record.get("response_artifact")
        if not isinstance(response, Mapping) or not isinstance(response.get("path"), str):
            raise core.HBQError("Accepted response artifact commitment is malformed")
        accepted_artifacts.append(_relative_commitment(directory, directory / response["path"]))
    lifecycle_artifacts = []
    if lifecycle_policy == runner.ATTEMPT_LIFECYCLE_POLICY:
        lifecycle_root = directory / "responses" / "attempt-lifecycle"
        lifecycle_artifacts = [
            _relative_commitment(directory, path)
            for path in sorted(lifecycle_root.glob("batch-*/attempt-*.json"))
        ]
    commitments = {"verdicts": _relative_commitment(directory, directory / "verdicts.jsonl"), "prompts": prompt_commitments, "accepted_response_artifacts": accepted_artifacts, "rejected_attempts": rejected, "provider_artifacts": provider_artifacts, "attempt_lifecycle": lifecycle_artifacts}
    if response_schema_mode is not None:
        batch_schema_commitments = [
            _relative_commitment(directory, directory / record["path"])
            for record in expected_configuration["batch_response_schemas"]
        ]
        if batch_schema_commitments != expected_configuration["batch_response_schemas"]:
            raise core.HBQError("Batch response-schema commitments differ")
        commitments["batch_response_schemas"] = batch_schema_commitments
    return {
        "run_sha256": _sha256(directory / "run.json"),
        "score_sha256": _sha256(score_path),
        "score_v2_sha256": _sha256(descendant_path),
        "verdict_count": len(persisted),
        "checkpoint_count": checkpoint_count,
        "rejected_attempt_count": len(rejected),
        "attempt_lifecycle_count": len(lifecycle_artifacts) // 2,
        "sessions": sessions,
        "session_list_commitment_sha256": hashlib.sha256(_canonical(sessions)).hexdigest(),
        "checkpoint_chain_head_sha256": chain_head,
        "commitments": commitments,
        "calibration": {"status": "UNAVAILABLE"},
    }
