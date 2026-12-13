"""Opt-in bank-based completion diagnostics; historical semantics unchanged.

Always recompute the historical report and a completion envelope from raw
verdict banks. Caller-supplied reports or numeric intervals are not accepted.
This is fixed-verdict scorer sensitivity, not evidence admission for synthetic
replacements, confidence, human alignment, promotion or execution authority.
"""
from __future__ import annotations

import json
import math
from typing import Any, Mapping, Sequence

from jsonschema import Draft202012Validator

from . import core, coverage_boundary, decision_readiness, scoring_completion_envelope, scoring_grouped_completion, grouped_omitted_completion
from .paths import schema_dir

POLICY = "finite_completion_decision_readiness_v1"
GROUPED_POLICY = "grouped_completion_decision_readiness_v1"
OMITTED_POLICY = "grouped_omitted_completion_decision_readiness_v1"
MAX_CASES = scoring_completion_envelope.MAX_CASES


def _threshold(value: float | None) -> None:
    if value is not None and (type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 100):
        raise ValueError("threshold must be a finite number from 0 through 100")


def _compute(modules, bundle, verdicts, *, artifact_id, task_contract, admission_policy, max_cases, completion_method, coverage_threshold_policy):
    if task_contract is not None and admission_policy in ("strict_import_v1", "strict_import_v2", "strict_import_v3", "strict_import_v4", "strict_import_v5", "strict_import_v6", "strict_import_v7"):
        schema = json.loads((schema_dir() / core.task_contract_schema_name(task_contract)).read_bytes())
        error = next(Draft202012Validator(schema).iter_errors(task_contract), None)
        if error is not None:
            location = ".".join(map(str, error.absolute_path)) or "contract"
            raise core.HBQError(f"Task contract violates its strict schema at {location}: {error.message}")
    if completion_method == "finite":
        envelope = scoring_completion_envelope.completion_envelope(
            modules, bundle, verdicts, artifact_id=artifact_id, task_contract=task_contract,
            admission_policy=admission_policy, max_cases=max_cases, coverage_threshold_policy=coverage_threshold_policy)
    elif completion_method == "grouped":
        if max_cases != MAX_CASES:
            raise ValueError("max_cases applies only to finite completion")
        envelope = scoring_grouped_completion.grouped_completion_envelope(
            modules, bundle, verdicts, artifact_id, task_contract, admission_policy=admission_policy,
            coverage_threshold_policy=coverage_threshold_policy)
    elif completion_method == "grouped_omitted":
        if max_cases != MAX_CASES:
            raise ValueError("max_cases applies only to finite completion")
        envelope = grouped_omitted_completion.grouped_omitted_envelope(
            modules, bundle, verdicts, artifact_id, task_contract, admission_policy=admission_policy,
            coverage_threshold_policy=coverage_threshold_policy)
    else:
        raise ValueError("unknown completion method")
    historical = core.score_bundle(modules, bundle, verdicts, artifact_id=artifact_id,
                                          task_contract=task_contract)
    coverage_boundary.apply_policy(historical, modules, bundle, task_contract=task_contract, policy=coverage_threshold_policy)
    reason = None
    if historical["hard_gate_status"] != "VALID":
        reason = "historical_hard_gate_invalid_or_unresolved"
    elif historical["status"] != "SCORED":
        reason = "historical_status_not_scored"
    elif completion_method == "finite" and envelope["status"] != "ENUMERATED_FIXED_VERDICT_COMPLETIONS":
        reason = envelope["status"]
    elif completion_method == "finite" and envelope.get("non_scored_completions") != 0:
        reason = "non_scored_completion"
    bounds = (envelope["numeric_completion_bounds"] if completion_method == "finite"
              else {"lower": envelope["lower"], "upper": envelope["upper"]})
    if reason is None and (type(bounds) is not dict or set(bounds) != {"lower", "upper"}
                          or any(type(bounds[k]) not in (int, float) or not math.isfinite(bounds[k])
                                 or not 0 <= bounds[k] <= 100 for k in ("lower", "upper"))
                          or bounds["lower"] > bounds["upper"]):
        reason = "completion_bounds_unavailable_or_malformed"
    return historical, envelope, None if reason else bounds, reason


def readiness(
    modules: Sequence[dict[str, Any]], bundle: dict[str, Any], verdicts: list[dict[str, Any]], *,
    artifact_id: str, threshold: float | None = None,
    task_contract: Mapping[str, Any] | None = None,
    admission_policy: str = "strict_import_v1", max_cases: int = MAX_CASES,
    completion_method: str = "finite", rounding_aware: bool = False,
    coverage_threshold_policy: str = coverage_boundary.HISTORICAL,
) -> dict[str, Any]:
    """Recompute an inclusive threshold relation from original verdict records.

    By default, the existing exact enumerator strictly admits the bank and permits at most
    MAX_CASES (19683) finite replacements per bank; callers may lower this cap.
    Unsupported inputs raise rather than emit a usable relation. Historical
    invalid/unresolved gates, non-SCORED reports, exceeded caps, and non-SCORED
    completions withhold numeric decision bounds. The opt-in ``grouped`` method
    requires its fixed-domain and gate guards and strict v2 or newer admission;
    it uses its own work limits and raises when unsupported. ``max_cases`` only
    controls the finite method. No report or interval input is accepted.
    Returned historical report/readiness retain their old semantics. Opt-in
    rounding_aware adds an enclosure for four-decimal completion endpoints.
    Explicit decimal coverage changes coverage eligibility, not score
    arithmetic or rounding. Grouped methods retain their existing guards.
    """
    _threshold(threshold)
    if type(rounding_aware) is not bool:
        raise ValueError("rounding_aware must be a boolean")
    if coverage_threshold_policy not in coverage_boundary.POLICIES:
        raise ValueError("unsupported coverage threshold policy")
    report, envelope, bounds, reason = _compute(
        modules, bundle, verdicts, artifact_id=artifact_id, task_contract=task_contract,
        admission_policy=admission_policy, max_cases=max_cases, completion_method=completion_method,
        coverage_threshold_policy=coverage_threshold_policy)
    relation = None if threshold is None else (
        "UNAVAILABLE" if reason else "ROBUSTLY_MEETS" if bounds["lower"] >= threshold
        else "ROBUSTLY_BELOW" if bounds["upper"] < threshold else "UNRESOLVED")
    result = {"policy": POLICY if completion_method == "finite" else OMITTED_POLICY if completion_method == "grouped_omitted" else GROUPED_POLICY, "historical_report": report,
            "historical_readiness": decision_readiness.decision_readiness(report, threshold=threshold),
            "completion_envelope": envelope,
            "completion_readiness": {"status": "UNAVAILABLE" if reason else "AVAILABLE",
                                     "reason": reason, "bounds": bounds,
                                     "threshold": threshold, "relation": relation,
                                     "convention": "score >= threshold"}}
    if coverage_threshold_policy == coverage_boundary.EXACT:
        result['policy'] = {'finite': 'finite_completion_readiness_decimal_coverage_v1',
                            'grouped': 'grouped_completion_readiness_decimal_coverage_v1',
                            'grouped_omitted': 'grouped_omitted_completion_readiness_decimal_coverage_v1'}[completion_method]
        result['coverage_threshold'] = coverage_boundary.binding()
        if result['completion_readiness']['reason'] == 'historical_status_not_scored':
            result['completion_readiness']['reason'] = 'original_status_not_scored_under_decimal_coverage'
    if rounding_aware:
        enclosure = None if bounds is None else decision_readiness._rounding_interval({"final_score": bounds})
        guarded = None if threshold is None else (
            "UNAVAILABLE" if enclosure is None else
            "ROBUSTLY_MEETS" if enclosure["lower"] >= threshold else
            "ROBUSTLY_BELOW" if enclosure["upper"] < threshold else "UNRESOLVED")
        result["rounding_aware_completion_readiness"] = {
            "policy": "four_decimal_completion_enclosure_v1",
            "assumption": "completion_scores_rounded_to_four_decimals_by_cwr_scorer",
            "unrounded_interval_enclosure": enclosure, "threshold_relation": guarded,
        }
    return result


def comparison(
    modules: Sequence[dict[str, Any]], bundle: dict[str, Any],
    left_verdicts: list[dict[str, Any]], right_verdicts: list[dict[str, Any]], *,
    left_artifact_id: str, right_artifact_id: str,
    task_contract: Mapping[str, Any] | None = None,
    admission_policy: str = "strict_import_v1", max_cases: int = MAX_CASES,
    completion_method: str = "finite", rounding_aware: bool = False,
    coverage_threshold_policy: str = coverage_boundary.HISTORICAL,
) -> dict[str, Any]:
    """Strictly separate recomputed ranges under shared supplied scorer inputs.

    Keep historical report-visible compatibility requirements. Dynamic task
    contexts are withheld because historical comparison needs a further context
    attestation; this API does not accept that attestation as proof.
    The finite cap applies separately to each bank (at most 2 * MAX_CASES combined).
    The optional grouped method uses its own per-bank limits and guards.
    Independent bank completions cover a Cartesian product, not shared latent
    evidence or a model/human preference claim. Touching endpoints do not rank.
    Opt-in rounding_aware adds a conservative comparison without changing the
    original rounded-score relation. Exact coverage applies to both banks and
    their completions under the selected method's existing guards.
    """
    args = dict(task_contract=task_contract, admission_policy=admission_policy, max_cases=max_cases,
                completion_method=completion_method, rounding_aware=rounding_aware,
                coverage_threshold_policy=coverage_threshold_policy)
    left = readiness(modules, bundle, left_verdicts, artifact_id=left_artifact_id, **args)
    right = readiness(modules, bundle, right_verdicts, artifact_id=right_artifact_id, **args)
    legacy = decision_readiness.interval_comparison(
        left["historical_report"], right["historical_report"],
        require_matching_coverage_policy=coverage_threshold_policy == coverage_boundary.EXACT)
    relation, reason = "INCONCLUSIVE", "completion_ranges_overlap_or_touch"
    a, b = left["completion_readiness"], right["completion_readiness"]
    if legacy["relation"] in ("INELIGIBLE", "INCOMPARABLE"):
        relation, reason = legacy["relation"], legacy["reason"]
    elif a["status"] != "AVAILABLE" or b["status"] != "AVAILABLE":
        relation, reason = "UNAVAILABLE", "one_or_both_completion_readiness_unavailable"
    elif a["bounds"]["lower"] > b["bounds"]["upper"]:
        relation, reason = "LEFT_ABOVE", "strictly_separated_completion_ranges"
    elif b["bounds"]["lower"] > a["bounds"]["upper"]:
        relation, reason = "RIGHT_ABOVE", "strictly_separated_completion_ranges"
    result = {"policy": POLICY if completion_method == "finite" else OMITTED_POLICY if completion_method == "grouped_omitted" else GROUPED_POLICY, "left": left, "right": right, "historical_comparison": legacy,
            "completion_comparison": {"relation": relation, "reason": reason,
                                      "full_context_provenance_established": False}}
    if coverage_threshold_policy == coverage_boundary.EXACT:
        result['policy'] = {'finite': 'finite_completion_pair_readiness_decimal_coverage_v1',
                            'grouped': 'grouped_completion_pair_readiness_decimal_coverage_v1',
                            'grouped_omitted': 'grouped_omitted_completion_pair_readiness_decimal_coverage_v1'}[completion_method]
        result['coverage_threshold'] = coverage_boundary.binding()
        result['historical_comparison_meaning'] = 'original banks under decimal coverage eligibility'
    if rounding_aware:
        ar = left["rounding_aware_completion_readiness"]["unrounded_interval_enclosure"]
        br = right["rounding_aware_completion_readiness"]["unrounded_interval_enclosure"]
        guarded, guarded_reason = relation, reason
        if guarded in ("LEFT_ABOVE", "RIGHT_ABOVE"):
            separated = ar["lower"] > br["upper"] if guarded == "LEFT_ABOVE" else br["lower"] > ar["upper"]
            if not separated:
                guarded, guarded_reason = "INCONCLUSIVE", "rounding_enclosures_overlap_or_touch"
        result["rounding_aware_completion_comparison"] = {
            "policy": "four_decimal_completion_comparison_v1", "relation": guarded,
            "reason": guarded_reason,
        }
    return result


def main(argv: Sequence[str] | None = None) -> int:
    """Evaluate saved verdict banks through the completion-aware API."""
    import argparse
    from pathlib import Path
    from .paths import bundles_path, registry_path
    from .strict_input import POLICY as STRICT_INPUT_POLICY, POLICIES as STRICT_INPUT_POLICIES, load_structured_input

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle")
    parser.add_argument("verdicts", type=Path)
    parser.add_argument("--artifact-id", required=True)
    parser.add_argument("--threshold", type=float)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--compare-artifact-id")
    parser.add_argument("--task-contract", type=Path)
    parser.add_argument("--admission-policy", choices=("strict_import_v1", "strict_import_v2", "strict_import_v3", "strict_import_v4", "strict_import_v5", "strict_import_v6", "strict_import_v7"), default="strict_import_v5")
    parser.add_argument("--input-policy", choices=("historical_v1", *STRICT_INPUT_POLICIES), default=STRICT_INPUT_POLICY)
    parser.add_argument("--max-cases", type=int)
    parser.add_argument("--completion-method", choices=("finite", "grouped", "grouped_omitted"), default="finite")
    parser.add_argument("--rounding-aware", action="store_true", help="Add conservative four-decimal completion enclosures")
    parser.add_argument("--coverage-threshold-policy", choices=coverage_boundary.POLICIES,
                        default=coverage_boundary.HISTORICAL, help="opt in to exact decimal coverage eligibility")
    args = parser.parse_args(argv)
    if bool(args.compare) != bool(args.compare_artifact_id):
        parser.error("--compare and --compare-artifact-id must be supplied together")
    if args.compare and args.threshold is not None:
        parser.error("--threshold applies to one bank; omit it when comparing")
    if args.completion_method in ("grouped", "grouped_omitted") and args.max_cases is not None:
        parser.error("--max-cases applies only to finite completion")

    def read_input(path):
        if args.input_policy == "historical_v1":
            return scoring_completion_envelope._read_input(path)
        value, receipt = load_structured_input(path, policy=args.input_policy)
        return value, receipt["sha256"]

    data, input_hash = read_input(args.verdicts)
    verdicts = core._normalize_verdict_records(data, reject_conflicting_compact_ids=True)
    contract, contract_hash = read_input(args.task_contract) if args.task_contract else (None, None)
    modules = core.load_modules(registry_path())
    bundle = core.resolve_bundle(core.load_bundles(bundles_path()), args.bundle)
    options = dict(task_contract=contract, admission_policy=args.admission_policy,
                   max_cases=MAX_CASES if args.max_cases is None else args.max_cases,
                   completion_method=args.completion_method, rounding_aware=args.rounding_aware,
                   coverage_threshold_policy=args.coverage_threshold_policy)
    other_hash = None
    if args.compare:
        other, other_hash = read_input(args.compare)
        other = core._normalize_verdict_records(other, reject_conflicting_compact_ids=True)
        result = comparison(modules, bundle, verdicts, other, left_artifact_id=args.artifact_id,
                            right_artifact_id=args.compare_artifact_id, **options)
    else:
        result = readiness(modules, bundle, verdicts, artifact_id=args.artifact_id,
                           threshold=args.threshold, **options)
    result["input_file_sha256"] = {"verdicts": input_hash, "comparison_verdicts": other_hash,
                                   "task_contract": contract_hash}
    result["input_parsing_policy"] = args.input_policy
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
