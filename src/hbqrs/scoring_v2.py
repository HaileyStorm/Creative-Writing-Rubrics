"""Versioned score-report v2 additions over the immutable v1 scorer."""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
import hashlib
import json
import math
from typing import Any, Callable, Mapping, Sequence

from jsonschema import Draft202012Validator

from . import core, coverage_boundary
from .paths import schema_dir
from .selector_integrity import admit_bundle_selectors


V2_SCHEMA = "../schema/hbq_score_report.v2.schema.json"
STRICT_ABSENCE_ADMISSION = "strict_import_v7"
IMPORT_ADMISSION_POLICIES = (
    "historical_permissive_v1", "strict_import_v1", "strict_import_v2", "strict_import_v3",
    "strict_import_v4", "strict_import_v5", "strict_import_v6", STRICT_ABSENCE_ADMISSION,
)
STRICT_IMPORT_POLICIES = IMPORT_ADMISSION_POLICIES[1:]
STRICT_IMPORT_V2_OR_LATER = IMPORT_ADMISSION_POLICIES[2:]
STRICT_IMPORT_V3_OR_LATER = IMPORT_ADMISSION_POLICIES[3:]


def admitted_artifact_id(
    artifact_id: str | None, task_contract: Mapping[str, Any] | None,
    admission: Mapping[str, Any] | None,
) -> str | None:
    """Carry a strictly admitted contract identity into the historical scorer."""
    if (admission is not None and admission.get("policy") in IMPORT_ADMISSION_POLICIES[2:]
            and artifact_id is None and task_contract is not None):
        contract_artifact = task_contract.get("artifact_id")
        if isinstance(contract_artifact, str) and contract_artifact.strip():
            return contract_artifact
    return artifact_id


def validate_import_admission(
    modules: Sequence[dict[str, Any]],
    bundle: dict[str, Any],
    verdicts: Sequence[dict[str, Any]],
    *,
    artifact_id: str | None = None,
    task_contract: Mapping[str, Any] | None = None,
    admission_policy: str = "strict_import_v1",
) -> dict[str, Any] | None:
    """Check new import structure/evidence declarations without rewriting votes.

    References and quotations are not grounded against artifact text here.
    Omitted questions stay unassessed; historical replay bypasses this policy.
    """
    if admission_policy == "historical_permissive_v1":
        return None
    return prepare_import_admission(
        modules, bundle, artifact_id=artifact_id, task_contract=task_contract,
        admission_policy=admission_policy,
    )(verdicts)


def prepare_import_admission(
    modules: Sequence[dict[str, Any]],
    bundle: dict[str, Any],
    *,
    artifact_id: str | None,
    task_contract: Mapping[str, Any] | None,
    admission_policy: str,
) -> Callable[[Sequence[dict[str, Any]]], dict[str, Any]]:
    """Validate definitions once and return the verdict admission for this bank."""
    if admission_policy not in IMPORT_ADMISSION_POLICIES[1:]:
        raise core.HBQError(f"Unknown import admission policy: {admission_policy}")
    level = IMPORT_ADMISSION_POLICIES.index(admission_policy)
    definition_schema_bytes = None
    if level >= 5:
        definition_schema_bytes = {
            "rubric": (schema_dir() / "hbq_rubric.schema.json").read_bytes(),
            "bundle": (schema_dir() / "hbq_bundle.schema.json").read_bytes(),
        }
        rubric_validator = Draft202012Validator(json.loads(definition_schema_bytes["rubric"]))
        bundle_validator = Draft202012Validator(json.loads(definition_schema_bytes["bundle"]))
        try:
            valid = (all(rubric_validator.is_valid(module) for module in modules)
                     and bundle_validator.is_valid(bundle))
        except RecursionError as exc:
            raise core.HBQError(f"{admission_policy}: definition nesting exceeds supported depth") from exc
        if not valid:
            raise core.HBQError(f"{admission_policy}: rubric or bundle violates its schema")
    if level >= 6:
        from .selector_integrity import require_unique_question_ids
        require_unique_question_ids(modules, policy=admission_policy)
    contract_schema_bytes = None
    if level >= 3 and task_contract is not None:
        contract_schema_bytes = (schema_dir() / core.task_contract_schema_name(task_contract)).read_bytes()
        contract_schema = json.loads(contract_schema_bytes)
        error = next(Draft202012Validator(contract_schema).iter_errors(task_contract), None)
        if error is not None:
            location = ".".join(map(str, error.absolute_path)) or "contract"
            raise core.HBQError(f"{admission_policy}: task contract violates schema at {location}")
    compiled = core.compile_bundle(modules, bundle, task_contract=task_contract)
    compiled_questions = core.compiled_questions(compiled)
    if level >= 4:
        counts = Counter(row["question"]["id"] for row in compiled_questions)
        duplicates = sorted(qid for qid, count in counts.items() if count > 1)
        if duplicates:
            raise core.HBQError(f"{admission_policy}: duplicate compiled criterion IDs: {', '.join(duplicates)}")
    schema_bytes = (schema_dir() / "hbq_verdict.schema.json").read_bytes()
    validator = Draft202012Validator(json.loads(schema_bytes))
    selected = {row["question"]["id"]: row["question"] for row in compiled_questions}
    always_applicable_gates: set[str] = set()
    if admission_policy == STRICT_ABSENCE_ADMISSION and task_contract is not None and core.task_contract_version(task_contract) == 2:
        binding_ids = set(compiled["task_contract"]["binding_requirement_ids"])
        always_applicable_gates = {
            qid for qid in binding_ids
            if selected[qid].get("verification", {}).get("method") == "absence"
        }
    contract_artifact = task_contract.get("artifact_id") if task_contract else None
    if level >= 2:
        for name, value in (("artifact_id", artifact_id), ("task contract artifact_id", contract_artifact)):
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise core.HBQError(f"{admission_policy}: {name} must be a nonblank string")
    if artifact_id is not None and contract_artifact is not None and artifact_id != contract_artifact:
        raise core.HBQError(f"{admission_policy}: artifact identity disagrees with task contract")

    def admit(verdicts: Sequence[dict[str, Any]]) -> dict[str, Any]:
        seen: set[str] = set()
        imported_artifact = artifact_id if artifact_id is not None else contract_artifact
        for index, record in enumerate(verdicts):
            error = next(validator.iter_errors(record), None)
            if error is not None:
                location = ".".join(map(str, error.path)) or "record"
                raise core.HBQError(f"{admission_policy}: record {index} violates verdict schema at {location}")
            qid = record["question_id"]
            if qid not in selected:
                raise core.HBQError(f"{admission_policy}: record {index} is not selected by this bundle")
            if qid in seen:
                raise core.HBQError(f"{admission_policy}: duplicate verdict for {qid}")
            seen.add(qid)
            if record["bundle_id"] != bundle["bundle_id"]:
                raise core.HBQError(f"{admission_policy}: bundle identity mismatch for {qid}")
            if not record["artifact_id"].strip():
                raise core.HBQError(f"{admission_policy}: empty artifact identity for {qid}")
            if imported_artifact is None:
                imported_artifact = record["artifact_id"]
            if record["artifact_id"] != imported_artifact:
                raise core.HBQError(f"{admission_policy}: artifact identity mismatch for {qid}")
            if not math.isfinite(record["confidence"]):
                raise core.HBQError(f"{admission_policy}: nonfinite confidence for {qid}")
            policy = selected[qid].get("evidence_policy", {})
            required = int(policy.get("minimum_references", 0)) if policy.get("required") else 0
            if record["verdict"] in {"YES", "NO"} and len(record["evidence"]) < required:
                raise core.HBQError(f"{admission_policy}: {qid} requires {required} evidence references")
            for evidence in record["evidence"]:
                if "quote" in evidence or not ({"exact_quote", "summary"} & evidence.keys()):
                    raise core.HBQError(f"{admission_policy}: {qid} requires typed exact_quote or summary evidence")
            if record["verdict"] == "NOT_APPLICABLE":
                if qid in always_applicable_gates:
                    raise core.HBQError(f"{admission_policy}: {qid} is a task-contract v2 absence gate and cannot be NOT_APPLICABLE")
                if not record.get("note", "").strip():
                    raise core.HBQError(f"{admission_policy}: {qid} lacks an activation-condition reason")
        if level >= 2 and imported_artifact is None:
            raise core.HBQError(f"{admission_policy}: an artifact identity is required")
        result = {
            "policy": admission_policy,
            "verdict_schema_sha256": hashlib.sha256(schema_bytes).hexdigest(),
            "validation_scope": "structure_and_declared_evidence_only",
            "supplied_questions": len(seen),
            "omitted_questions": len(selected) - len(seen),
        }
        if level >= 3:
            result["validation_scope"] = "task_contract_schema_and_verdict_structure_and_declared_evidence_only"
            result["task_contract_schema_sha256"] = (
                hashlib.sha256(contract_schema_bytes).hexdigest() if contract_schema_bytes is not None else None
            )
        if level >= 4:
            result["validation_scope"] = "unique_compiled_criterion_ids_and_task_contract_schema_and_verdict_structure_and_declared_evidence_only"
            result["compiled_questions"] = len(compiled_questions)
        if level >= 5:
            result["validation_scope"] = "rubric_and_bundle_schema_unique_compiled_ids_task_contract_and_verdict_structure"
            result["rubric_schema_sha256"] = hashlib.sha256(definition_schema_bytes["rubric"]).hexdigest()
            result["bundle_schema_sha256"] = hashlib.sha256(definition_schema_bytes["bundle"]).hexdigest()
        if level >= 6:
            result["validation_scope"] = "unique_rubric_question_ids_" + result["validation_scope"]
        if admission_policy == STRICT_ABSENCE_ADMISSION:
            result["validation_scope"] += "_and_v2_absence_gate_applicability"
        return result

    return admit


def _weighted_median(values: Sequence[tuple[float, float]]) -> float | None:
    """Return the lower weighted median; an exact-half tie selects the lower value."""

    positive = sorted((value, weight) for value, weight in values if weight > 0)
    total_weight = sum(weight for _, weight in positive)
    if total_weight <= 0:
        return None
    running_weight = 0.0
    for value, weight in positive:
        running_weight += weight
        if running_weight * 2 >= total_weight:
            return value
    return positive[-1][0]


def _role_aggregate(
    records: Sequence[Mapping[str, Any]],
    *,
    normalized_verdicts: Mapping[str, Mapping[str, Any]],
    effective_states: Mapping[str, str],
) -> dict[str, Any]:
    assessed: list[tuple[float, float]] = []
    applicable_count = 0
    applicable_weight = 0.0
    applicable_weights: list[float] = []
    assessed_weight = 0.0
    confidence_mass = 0.0
    for record in records:
        question_id = str(record["question"]["id"])
        state = effective_states[question_id]
        weight = float(record["effective_weight"])
        if state == "NOT_APPLICABLE":
            continue
        applicable_count += 1
        applicable_weight += weight
        applicable_weights.append(weight)
        if state not in {"YES", "NO"}:
            continue
        confidence = float(normalized_verdicts[question_id]["confidence"])
        assessed.append((confidence, weight))
        assessed_weight += weight
        confidence_mass += confidence * weight
    if assessed_weight and any(core._underflowed_product(confidence, weight) for confidence, weight in assessed):
        assessed_scale = max(weight for _, weight in assessed)
        weighted_mean = sum(confidence * (weight / assessed_scale) for confidence, weight in assessed) / sum(
            weight / assessed_scale for _, weight in assessed
        )
        applicable_scale = max(applicable_weights)
        effective_mass = sum(confidence * (weight / applicable_scale) for confidence, weight in assessed) / sum(
            weight / applicable_scale for weight in applicable_weights
        )
    else:
        weighted_mean = confidence_mass / assessed_weight if assessed_weight else None
        effective_mass = confidence_mass / applicable_weight if assessed_weight and applicable_weight else None
    return {
        "question_count": len(records),
        "applicable_count": applicable_count,
        "assessed_count": len(assessed),
        "applicable_effective_weight": core._report_weight(applicable_weight),
        "assessed_effective_weight": core._report_weight(assessed_weight),
        "assessed_raw_confidence_weighted_mean": (
            None if weighted_mean is None else round(weighted_mean, 4)
        ),
        "assessed_raw_confidence_weighted_median": (
            None if (median := _weighted_median(assessed)) is None else round(median, 4)
        ),
        "assessed_effective_weight_threshold_shares": {
            f"gte_{threshold}": (
                round(
                    sum(weight for confidence, weight in assessed if confidence >= cutoff)
                    / assessed_weight,
                    4,
                )
                if assessed_weight
                else None
            )
            for threshold, cutoff in (("0_5", 0.5), ("0_75", 0.75), ("0_9", 0.9))
        },
        "effective_confidence_mass": {
            "value": (
                None if effective_mass is None else round(effective_mass, 4)
            ),
            "is_coverage": False,
        },
    }


def _confidence_diagnostics(
    modules: Sequence[dict[str, Any]],
    bundle: dict[str, Any],
    verdicts: Sequence[dict[str, Any]],
    *,
    task_contract: Mapping[str, Any] | None,
) -> dict[str, Any]:
    """Derive secondary diagnostics from the same normalized v1 verdict semantics."""

    compiled = core.compile_bundle(modules, bundle, task_contract=task_contract)
    verdict_by_id, issues = core._verdict_index(verdicts)
    selected: dict[str, Mapping[str, Any]] = {}
    for record in (
        list(compiled["domain_questions"])
        + list(compiled["hard_gates"])
        + list(compiled["supplemental_questions"])
    ):
        selected.setdefault(str(record["question"]["id"]), record)
    for group in compiled["penalty_groups"]:
        for record in group["questions"]:
            selected.setdefault(str(record["question"]["id"]), record)
    normalized = {
        question_id: core._get_verdict(record, verdict_by_id, issues)
        for question_id, record in selected.items()
    }
    effective_states = {
        question_id: str(verdict["verdict"])
        for question_id, verdict in normalized.items()
    }
    core._enforce_subjective_ladders(compiled, effective_states, issues)
    penalty_records = [
        record for group in compiled["penalty_groups"] for record in group["questions"]
    ]
    return {
        "diagnostic_version": 1,
        "status": "DESCRIPTIVE_UNCALIBRATED",
        "disclosure": (
            "Raw evaluator confidence descriptives only; they do not change canonical scores, "
            "coverage, bounds, gates, penalties, or status. Each role aggregate is "
            "effective-leaf-weighted: sum(confidence_i * effective_weight_i) / "
            "sum(effective_weight_i) across assessed leaves. Threshold shares use the same "
            "assessed effective-weight denominator. The weighted median selects the lower "
            "confidence at an exact-half tie. Legacy report.confidence is retained as a "
            "deprecated compatibility field: its domain-point-weighted formula is "
            "sum(domain_points * domain_confidence) / sum(domain_points) across assessed domains."
        ),
        "roles": {
            "domain": _role_aggregate(
                compiled["domain_questions"],
                normalized_verdicts=normalized,
                effective_states=effective_states,
            ),
            "hard_gate": _role_aggregate(
                compiled["hard_gates"],
                normalized_verdicts=normalized,
                effective_states=effective_states,
            ),
            "penalty": _role_aggregate(
                penalty_records,
                normalized_verdicts=normalized,
                effective_states=effective_states,
            ),
            "supplemental": _role_aggregate(
                compiled["supplemental_questions"],
                normalized_verdicts=normalized,
                effective_states=effective_states,
            ),
        },
        "calibration": {
            "status": "UNAVAILABLE",
            "exact_fingerprint": None,
            "reason": (
                "A single score has no polarity comparison, repeat judgments, or outcome history; "
                "no calibration inference is made."
            ),
        },
    }


def _validate_v2(report: Mapping[str, Any]) -> None:
    schema = core.load_data(schema_dir() / "hbq_score_report.v2.schema.json")
    errors = sorted(Draft202012Validator(schema).iter_errors(report), key=lambda error: list(error.path))
    if errors:
        path = ".".join(str(part) for part in errors[0].path) or "<root>"
        raise core.HBQError(f"Internal v2 score report violates its schema at {path}: {errors[0].message}")


def score_report_version(report: Mapping[str, Any]) -> int:
    """Identify a persisted score report without reinterpreting an old parent."""

    version = report.get("report_version")
    schema = report.get("$schema")
    if version is None:
        return 1
    if version == 2 and schema == V2_SCHEMA:
        _validate_v2(report)
        return 2
    raise core.HBQError(
        "Unsupported score report version/schema pair; expected an unversioned v1 report or "
        f"report_version 2 with {V2_SCHEMA!r}"
    )


def score_bundle(
    modules: Sequence[dict[str, Any]],
    bundle: dict[str, Any],
    verdicts: Sequence[dict[str, Any]],
    *,
    artifact_id: str | None = None,
    task_contract: Mapping[str, Any] | None = None,
    admission_policy: str = "historical_permissive_v1",
    coverage_threshold_policy: str = coverage_boundary.HISTORICAL,
    selector_policy: str | None = None,
) -> dict[str, Any]:
    """Score a verdict bank, optionally checking and recording a bundle selector policy."""

    if selector_policy is not None:
        admit_bundle_selectors(modules, bundle, selector_policy)
    admission = validate_import_admission(
        modules, bundle, verdicts, artifact_id=artifact_id,
        task_contract=task_contract, admission_policy=admission_policy,
    )
    report = deepcopy(
        core.score_bundle(
            modules,
            bundle,
            verdicts,
            artifact_id=admitted_artifact_id(artifact_id, task_contract, admission),
            task_contract=task_contract,
        )
    )
    coverage_boundary.apply_policy(report, modules, bundle, task_contract=task_contract,
                                   policy=coverage_threshold_policy)
    report["$schema"] = V2_SCHEMA
    report["report_version"] = 2
    if admission is not None:
        report["import_admission"] = admission
    if selector_policy is not None:
        report["selector_policy"] = selector_policy
    report["confidence_diagnostics"] = _confidence_diagnostics(
        modules,
        bundle,
        verdicts,
        task_contract=task_contract,
    )
    core._reject_nonfinite_report(report)
    _validate_v2(report)
    return report
