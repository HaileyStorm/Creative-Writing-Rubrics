"""Opt-in descriptive diagnostics over existing scores; never rescore or promote.

Bounds describe rubric sensitivity to unassessed verdicts, not statistical
confidence intervals or calibrated model confidence. The historical scorer and
its positive-only coverage retain their existing meaning.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from decimal import Decimal
from pathlib import Path
import re
import sys
from typing import Any, Mapping, Sequence

from .core import HBQError
from .coverage_boundary import EXACT as EXACT_COVERAGE, HISTORICAL as HISTORICAL_COVERAGE


POLICY = "descriptive_decision_readiness_v1"
COMPARISON_POLICY = "strict_interval_comparison_v1"
MATCHING_COVERAGE_POLICY = "strict_interval_comparison_matching_coverage_v1"
_STATES = {"YES", "NO", "CANNOT_ASSESS", "NOT_APPLICABLE"}


def _number(value: Any, name: str, low: float = 0, high: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise HBQError(f"{name} must be a finite number")
    try:
        number = float(value)
    except OverflowError as error:
        raise HBQError(f"{name} must be a finite number") from error
    if not math.isfinite(number):
        raise HBQError(f"{name} must be a finite number")
    if value < low or (high is not None and value > high):
        raise HBQError(f"{name} is outside its allowed range")
    return number


def _rows(value: Any, name: str) -> list[Mapping[str, Any]]:
    if not isinstance(value, list) or not all(isinstance(row, Mapping) for row in value):
        raise HBQError(f"{name} must be a list of objects")
    return value


def validate_saved_hard_gates(report: Mapping[str, Any]) -> None:
    """Check recorded effective gate verdicts against the scorer's summary."""
    if "hard_gates" not in report:
        return  # Older score parents can contain only the summary.
    states = set()
    for item in _rows(report["hard_gates"], "hard_gates"):
        state = item.get("verdict")
        if not isinstance(state, str) or state not in _STATES:
            raise HBQError("hard_gates.verdict is unsupported")
        states.add(state)
    expected = "INVALID" if "NO" in states else "UNRESOLVED" if "CANNOT_ASSESS" in states else "VALID"
    if report.get("hard_gate_status") != expected:
        raise HBQError(f"hard_gate_status conflicts with saved gate verdicts: expected {expected}")


def _assessment(groups: Sequence[Mapping[str, Any]], name: str) -> dict[str, Any]:
    applicable = assessed = 0.0
    unassessed_count = 0
    unassessed_items = []
    for group in groups:
        for question in _rows(group.get("questions"), f"{name}.questions"):
            weight = _number(question.get("weight"), f"{name}.question.weight")
            state = question.get("verdict")
            if not isinstance(state, str) or state not in _STATES:
                raise HBQError(f"{name}.question.verdict is unsupported")
            if state == "NOT_APPLICABLE":
                continue
            applicable += weight
            if not math.isfinite(applicable):
                raise HBQError(f"{name} applicable weight total must be finite")
            if state == "CANNOT_ASSESS":
                unassessed_count += 1
                unassessed_items.append({
                    "question_id": question.get("question_id"),
                    "module_id": question.get("module_id", group.get("module_id")),
                    "weight": weight,
                })
            else:
                assessed += weight
    return {
        "applicable_weight": applicable,
        "assessed_weight": assessed,
        "unassessed_questions": unassessed_count,
        "unassessed_items": unassessed_items,
        "complete": unassessed_count == 0,
    }


def _deduction_trace(report: Mapping[str, Any]) -> dict[str, Any]:
    """Explain the observed score using saved four-place values, not leaf rescoring."""
    def points(block, name, *, nullable=False, high=None):
        if not isinstance(block, Mapping) or "observed" not in block:
            raise HBQError(f"Deduction trace requires {name}.observed")
        value = block["observed"]
        if nullable and value is None:
            return None
        _number(value, name, high=high)
        if round(value, 4) != value:
            raise HBQError(f"{name} requires four-decimal scorer values")
        return Decimal(str(value))

    base = points(report.get("base_score"), "base_score", nullable=True, high=100)
    total = points(report.get("penalty_deduction"), "penalty_deduction")
    final = points(report["final_score"], "final_score", nullable=True, high=100)
    modules = []
    subtotal = Decimal(0)
    for group in report["penalties"]:
        amount = points(group.get("deduction"), "penalty deduction")
        subtotal += amount
        modules.append({
            "module_id": group.get("module_id"), "deduction": float(amount),
            "no_questions": [q.get("question_id") for q in group["questions"] if q["verdict"] == "NO"],
        })
    # Every module and the total are independently rounded to four places.
    unit = Decimal("0.00005")
    if abs(subtotal-total) > (len(modules)+1)*unit:
        raise HBQError("Module deductions disagree with the recorded total")
    if (base is None) != (final is None):
        raise HBQError("Base and final observation availability differs")
    net = None if base is None else base-total
    if net is None:
        state = "UNOBSERVED"
    elif abs(max(0, net)-final) > 3*unit:
        raise HBQError("Recorded final score conflicts with base and deductions")
    elif final > 0:
        state = "ABOVE_FLOOR"
    elif net < -2*unit:
        state = "CLIPPED"
    else:
        state = "ZERO_WITHIN_ROUNDING"
    return {"base": None if base is None else float(base), "deduction": float(total),
            "difference_before_floor": None if net is None else float(net),
            "final": None if final is None else float(final), "floor_state": state,
            "modules": modules}


def decision_readiness(report: Mapping[str, Any], *, threshold: float | None = None,
                       explain_deductions: bool = False) -> dict[str, Any]:
    """Describe completeness and an inclusive ``score >= threshold`` relation.

    Inputs are trusted local v1/v2 score reports. This checks only fields needed
    for diagnostics, and does not establish evidence validity or literary truth.
    """
    if not isinstance(report, Mapping):
        raise HBQError("score report must be an object")
    for name in ("bundle_id", "artifact_id", "status"):
        if not isinstance(report.get(name), str) or not report[name]:
            raise HBQError(f"score report requires {name}")
    gate = report.get("hard_gate_status")
    if not isinstance(gate, str) or gate not in {"VALID", "INVALID", "UNRESOLVED"}:
        raise HBQError("score report requires a supported hard_gate_status")
    validate_saved_hard_gates(report)
    coverage = _number(report.get("coverage"), "coverage", high=1)
    domains = _rows(report.get("domains"), "domains")
    penalties = _rows(report.get("penalties"), "penalties")
    positive = _assessment(domains, "domains")
    positive["weighted_coverage"] = coverage
    positive["complete"] = positive["complete"] and positive["applicable_weight"] > 0
    penalty = _assessment(penalties, "penalties")
    penalty["assessed_coverage"] = (
        penalty["assessed_weight"] / penalty["applicable_weight"]
        if penalty["applicable_weight"] else 1.0
    )
    penalty["coverage_basis"] = "pooled_applicable_effective_leaf_weight"
    score = report.get("final_score")
    if not isinstance(score, Mapping) or not {"observed", "lower", "upper"} <= score.keys():
        raise HBQError("score report requires final_score observed/lower/upper")
    observed = score["observed"]
    if observed is not None:
        _number(observed, "final_score.observed", high=100)
    lower, upper = score["lower"], score["upper"]
    if (lower is None) != (upper is None):
        raise HBQError("final_score bounds must both be numbers or both be null")
    if lower is not None:
        _number(lower, "final_score.lower", high=100)
        _number(upper, "final_score.upper", high=100)
        if lower > upper:
            raise HBQError("final_score lower exceeds upper")
        if observed is not None and not lower <= observed <= upper:
            raise HBQError("final_score.observed falls outside the reported bounds")
    eligible = gate == "VALID"
    fully_assessed = eligible and positive["complete"] and penalty["complete"]
    usable = observed is not None and lower is not None
    relation = None
    if threshold is not None:
        threshold = _number(threshold, "threshold", high=100)
        relation = (
            "UNAVAILABLE" if lower is None else
            "ROBUSTLY_MEETS" if lower >= threshold else
            "ROBUSTLY_BELOW" if upper < threshold else "UNRESOLVED"
        )
    return {
        "policy": POLICY,
        "artifact_id": report["artifact_id"],
        "bundle_id": report["bundle_id"],
        "reported_status": report["status"],
        **({"deduction_trace": _deduction_trace(report)} if explain_deductions else {}),
        "hard_gate_status": gate,
        "eligible": eligible,
        "positive": positive,
        "penalties": penalty,
        "fully_assessed": fully_assessed,
        "fully_assessed_point_score": (
            fully_assessed and usable and report["status"] == "SCORED" and lower == upper
        ),
        "scalar_interval": {
            "observed": observed, "lower": lower, "upper": upper,
            "width": None if lower is None else upper - lower,
            "meaning": "rubric_sensitivity_bounds_not_statistical_confidence",
        },
        "threshold": None if threshold is None else {
            "value": threshold, "convention": "score >= threshold",
            "relation": relation, "basis": "scalar_bounds_only_hard_gate_eligibility_is_separate",
        },
    }


def _structure(report: Mapping[str, Any]) -> dict[str, Any]:
    def questions(group: Mapping[str, Any], weighted: bool = True) -> list[tuple[Any, ...]]:
        result = []
        for question in _rows(group.get("questions"), "comparison questions"):
            qid = question.get("question_id")
            if not isinstance(qid, str) or not qid:
                raise HBQError("comparison requires question_id")
            result.append((qid, question.get("module_id"),
                           question.get("weight") if weighted else None,
                           question.get("verdict") != "NOT_APPLICABLE"))
        return sorted(result, key=lambda row: row[0])

    gates = _rows(report.get("hard_gates"), "hard_gates")
    return {
        "standard": report.get("standard"),
        "bundle_id": report["bundle_id"],
        "bundle_version": report.get("bundle_version"),
        "minimum_coverage": report.get("minimum_coverage"),
        "task_contract": report.get("task_contract"),
        "domains": sorted([
            (group.get("domain_id"), group.get("nominal_points"), questions(group))
            for group in report["domains"]
        ], key=lambda row: str(row[0])),
        "penalties": sorted([
            (group.get("module_id"), group.get("cap_points"), questions(group))
            for group in report["penalties"]
        ], key=lambda row: str(row[0])),
        "hard_gates": questions({"questions": gates}, weighted=False),
    }


def _weight_adjustments(report: Mapping[str, Any]) -> dict | None:
    """Read effective overrides, not profile labels or rounded leaf weights."""
    audit = report.get("weight_profile")
    if (not isinstance(audit, Mapping) or type(audit.get("materialization_version")) is not int
            or audit["materialization_version"] != 1 or audit.get("bundle_id") != report["bundle_id"]):
        return None
    fields = {
        "domain_weights": (("domain_id",), "effective_points"),
        "component_weights": (("domain_id", "module_id"), "effective_weight"),
        "group_weights": (("group_id",), "effective_weight"),
        "question_weights": (("question_id",), "effective_weight"),
        "penalty_caps": (("module_id",), "effective_cap_points"),
    }
    effective = audit.get("effective")
    if not isinstance(effective, Mapping) or effective.keys() != fields.keys():
        return None
    values = {}
    for collection, (ids, field) in fields.items():
        if not isinstance(effective[collection], list):
            return None
        for row in effective[collection]:
            if not isinstance(row, Mapping):
                return None
            key = (collection, *(row.get(k) for k in ids))
            if any(not isinstance(k, str) or not k for k in key) or key in values:
                return None
            value = row.get(field)
            if type(value) not in (float, int) or not 0 <= value <= sys.float_info.max:
                return None
            if field == "effective_weight" and value == 0:
                return None
            values[key] = value
    return values if audit.get("identity") is (not values) else None


def comparison_visible_differences(left: Mapping[str, Any], right: Mapping[str, Any]) -> dict[str, Any]:
    """Describe differing report-visible structures without changing comparison results.

    Field names are coarse: ``domains`` includes question membership, weight
    and applicability. Contract or question content is not returned. Matching
    fields do not establish matching prompts, judge, source or provenance.
    """
    decision_readiness(left)
    decision_readiness(right)
    a, b = _structure(left), _structure(right)
    fields = [name for name in ("standard", "bundle_id", "bundle_version", "minimum_coverage",
                                "task_contract", "domains", "penalties", "hard_gates")
              if a[name] != b[name]]
    fields.extend(name for name in ("scoring_policy", "scoring_context") if left.get(name) != right.get(name))
    if _weight_adjustments(left) != _weight_adjustments(right):
        fields.append("weight_profile")
    return {"policy": "visible_comparison_differences_v1", "left_bundle_id": left["bundle_id"],
            "right_bundle_id": right["bundle_id"], "different_fields": fields}


def comparison_question_differences(left: Mapping[str, Any], right: Mapping[str, Any]) -> dict[str, Any]:
    """Identify report-visible question differences without interpreting them.

    Keys include scoring role and group, so moving a question appears as a
    removal and an addition. This is not a comparison of prompt text or
    evidence and does not change strict comparison eligibility.
    """
    decision_readiness(left)
    decision_readiness(right)

    def index(report: Mapping[str, Any]) -> dict[tuple[str, str, str], tuple[Any, Any, bool]]:
        structure = _structure(report)
        indexed: dict[tuple[str, str, str], tuple[Any, Any, bool]] = {}
        groups = [("domain", group, rows) for group, _, rows in structure["domains"]]
        groups += [("penalty", group, rows) for group, _, rows in structure["penalties"]]
        groups.append(("hard_gate", "", structure["hard_gates"]))
        for role, group, rows in groups:
            if not isinstance(group, str):
                raise HBQError("question explanation requires string group identifiers")
            for question_id, module_id, weight, applicable in rows:
                key = (role, group, question_id)
                if key in indexed:
                    raise HBQError("question explanation requires unique question identities per group")
                indexed[key] = (module_id, weight, applicable)
        return indexed

    a, b = index(left), index(right)
    changes = []
    for role, group, question_id in sorted(a.keys() | b.keys()):
        key = (role, group, question_id)
        x, y = a.get(key), b.get(key)
        if x == y:
            continue
        changed = (["membership"] if x is None or y is None else
                   [name for name, av, bv in zip(("module_id", "weight", "applicable"), x, y) if av != bv])
        changes.append({"role": role, "group_id": group or None, "question_id": question_id,
                        "different_fields": changed,
                        "left": None if x is None else {"module_id": x[0], "weight": x[1], "applicable": x[2]},
                        "right": None if y is None else {"module_id": y[0], "weight": y[1], "applicable": y[2]}})
    return {"policy": "visible_question_differences_v1", "changes": changes,
            "limitation": "Report-visible membership, module, weight and applicability only; not evidence of error, full context equivalence or a changed comparison decision."}



def comparison_assessed_support(left: Mapping[str, Any], right: Mapping[str, Any]) -> dict[str, Any]:
    """Describe assessment support for matching applicable scored leaves only.

    This is a report-visible diagnostic, not a comparison eligibility check.
    """
    decision_readiness(left)
    decision_readiness(right)

    def index(report: Mapping[str, Any]) -> dict[tuple[str, str, str], tuple[Any, str]]:
        result = {}
        for role, groups, group_key in (("domain", report["domains"], "domain_id"),
                                         ("penalty", report["penalties"], "module_id")):
            for group in groups:
                group_id = group.get(group_key)
                if not isinstance(group_id, str) or not group_id:
                    raise HBQError("support explanation requires group identifiers")
                for question in group["questions"]:
                    qid = question.get("question_id")
                    if not isinstance(qid, str) or not qid:
                        raise HBQError("support explanation requires question identifiers")
                    key = (role, group_id, qid)
                    if key in result:
                        raise HBQError("support explanation requires unique question identities per group")
                    result[key] = (question.get("module_id", group.get("module_id")), question["verdict"])
        return result

    a, b = index(left), index(right)
    changes = []
    jointly_assessed = jointly_unassessed = excluded = 0
    for key in sorted(a.keys() | b.keys()):
        x, y = a.get(key), b.get(key)
        if (x is None or y is None or not isinstance(x[0], str) or not x[0]
                or x[0] != y[0] or "NOT_APPLICABLE" in (x[1], y[1])):
            excluded += 1
            continue
        xa, ya = x[1] in {"YES", "NO"}, y[1] in {"YES", "NO"}
        if xa and ya:
            jointly_assessed += 1
        elif not xa and not ya:
            jointly_unassessed += 1
        else:
            changes.append({"role": key[0], "group_id": key[1], "question_id": key[2],
                            "assessed_on": "left" if xa else "right"})
    return {"policy": "visible_assessed_support_v1", "changes": changes,
            "left_only_assessed": sum(x["assessed_on"] == "left" for x in changes),
            "right_only_assessed": sum(x["assessed_on"] == "right" for x in changes),
            "jointly_assessed": jointly_assessed, "jointly_unassessed": jointly_unassessed,
            "excluded_unmatched_or_inapplicable": excluded,
            "limitation": "Matched applicable domain and penalty leaves only; report-visible states do not verify weights, evidence, provenance, or the cause of unassessability. Does not change comparison decisions."}


def _coverage_policy(report: Mapping[str, Any]) -> str | None:
    """Interpret only coverage-policy metadata emitted by the known scorers."""
    if "coverage_decision" not in report:
        return HISTORICAL_COVERAGE
    decision = report["coverage_decision"]
    if isinstance(decision, Mapping) and decision.get("policy") == EXACT_COVERAGE:
        return EXACT_COVERAGE
    return None


def interval_comparison(
    left: Mapping[str, Any], right: Mapping[str, Any], *,
    comparison_context_sha256: str | None = None,
    require_matching_coverage_policy: bool = False,
    require_matching_weight_audit: bool = False,
) -> dict[str, Any]:
    """Compare compatible eligible report bounds with strict separation.

    A shared context digest is the caller's attestation that both reports use
    the same frozen conditions; this module cannot verify that external binding.
    Bare dynamic-contract metadata omits question/source content and is
    insufficient. Null-contract comparisons establish report structure only,
    not model, prompt, source-revision, or full frozen-context equivalence.
    """
    a, b = decision_readiness(left), decision_readiness(right)
    if comparison_context_sha256 is not None and not re.fullmatch(r"[0-9a-fA-F]{64}", comparison_context_sha256):
        raise HBQError("comparison_context_sha256 must be a SHA-256 hex digest")
    result: dict[str, Any] = {
        "policy": COMPARISON_POLICY,
        "left_artifact_id": left["artifact_id"], "right_artifact_id": right["artifact_id"],
        "relation": "INCONCLUSIVE", "reason": "intervals_overlap_or_touch",
        "compatibility_basis": "report_visible_bundle_question_role_weight_and_applicability",
        "full_context_attestation": (
            "caller_supplied_shared_digest" if comparison_context_sha256 else "not_established"
        ),
        "comparison_context_sha256": comparison_context_sha256,
        "interval_meaning": "rubric_sensitivity_bounds_not_statistical_confidence",
    }
    left_policy = right_policy = None
    if require_matching_coverage_policy:
        left_policy, right_policy = _coverage_policy(left), _coverage_policy(right)
        result.update(policy=MATCHING_COVERAGE_POLICY,
                      left_coverage_threshold_policy=left_policy,
                      right_coverage_threshold_policy=right_policy)
    if require_matching_weight_audit:
        left_weights, right_weights = _weight_adjustments(left), _weight_adjustments(right)
        result.update(policy="strict_interval_comparison_weight_audit_v1",
                      compatibility_basis="report_visible_structure_and_recorded_weight_adjustments",
                      require_matching_coverage_policy=require_matching_coverage_policy,
                      left_weight_audit_available=left_weights is not None,
                      right_weight_audit_available=right_weights is not None)
    if not a["eligible"] or not b["eligible"]:
        result.update(relation="INELIGIBLE", reason="hard_gate_invalid_or_unresolved")
    elif any(not report.get("standard") or not report.get("bundle_version") for report in (left, right)):
        result.update(relation="INCOMPARABLE", reason="report_scoring_context_incomplete")
    elif left.get("scoring_policy") != right.get("scoring_policy"):
        result.update(relation="INCOMPARABLE", reason="scoring_policy_differs")
    elif left.get("scoring_policy") is not None and any(not report.get("scoring_context") for report in (left, right)):
        result.update(relation="INCOMPARABLE", reason="declared_scoring_policy_context_incomplete")
    elif left.get("scoring_context") != right.get("scoring_context"):
        result.update(relation="INCOMPARABLE", reason="scoring_context_commitments_differ")
    elif _structure(left) != _structure(right):
        result.update(relation="INCOMPARABLE", reason="report_scoring_context_differs")
    elif (left.get("task_contract") is not None or right.get("task_contract") is not None) and not comparison_context_sha256:
        result.update(relation="INCOMPARABLE", reason="dynamic_task_contract_requires_frozen_context_attestation")
    elif require_matching_coverage_policy and (left_policy is None or right_policy is None):
        result.update(relation="INCOMPARABLE", reason="coverage_threshold_policy_unavailable")
    elif require_matching_coverage_policy and left_policy != right_policy:
        result.update(relation="INCOMPARABLE", reason="coverage_threshold_policy_differs")
    elif require_matching_weight_audit and (left_weights is None or right_weights is None):
        result.update(relation="INCOMPARABLE", reason="weight_audit_unavailable")
    elif require_matching_weight_audit and left_weights != right_weights:
        result.update(relation="INCOMPARABLE", reason="effective_weight_adjustments_differ")
    elif any(report["status"] != "SCORED" for report in (left, right)):
        result.update(reason="report_status_not_scored")
    elif any(item["scalar_interval"]["observed"] is None for item in (a, b)):
        result.update(reason="observed_scalar_unavailable")
    elif any(item["scalar_interval"]["lower"] is None for item in (a, b)):
        result.update(reason="scalar_bounds_unavailable")
    else:
        ai, bi = a["scalar_interval"], b["scalar_interval"]
        if ai["lower"] > bi["upper"]:
            result.update(relation="LEFT_ABOVE", reason="strictly_separated_bounds")
        elif bi["lower"] > ai["upper"]:
            result.update(relation="RIGHT_ABOVE", reason="strictly_separated_bounds")
    return result



def _rounding_interval(report: Mapping[str, Any]) -> dict[str, float] | None:
    """Conservatively reverse four-place score rounding, assuming scorer provenance."""
    bounds = report["final_score"]
    lower, upper = bounds["lower"], bounds["upper"]
    if lower is None:
        return None
    for value in (lower, upper):
        if round(value, 4) != value:
            raise HBQError("rounding-aware mode requires four-decimal scorer bounds")
    # One outward ULP protects the enclosure from floating-point subtraction.
    low = math.nextafter(float(lower) - 0.00005, -math.inf)
    high = math.nextafter(float(upper) + 0.00005, math.inf)
    return {"lower": low, "upper": high}


def rounding_aware_readiness(report: Mapping[str, Any], *, threshold: float | None = None) -> dict[str, Any]:
    """Opt-in enclosure, conditional on final bounds being rounded by the CWR scorer.

    This cannot verify the report's producer, recover lost precision or resolve
    other uncertainty in a scoring interval.
    """
    saved = decision_readiness(report, threshold=threshold)
    interval = _rounding_interval(report)
    relation = None
    if threshold is not None:
        value = _number(threshold, "threshold", high=100)
        relation = ("UNAVAILABLE" if interval is None else
                    "ROBUSTLY_MEETS" if interval["lower"] >= value else
                    "ROBUSTLY_BELOW" if interval["upper"] < value else "UNRESOLVED")
    return {"policy": "four_decimal_rounding_enclosure_v1",
            "assumption": "final_bounds_rounded_to_four_decimals_by_cwr_scorer",
            "unrounded_interval_enclosure": interval,
            "threshold_relation": relation,
            "reported_readiness": saved}


def rounding_aware_comparison(left: Mapping[str, Any], right: Mapping[str, Any], *,
                              comparison_context_sha256: str | None = None,
                              require_matching_coverage_policy: bool = False,
                              require_matching_weight_audit: bool = False) -> dict[str, Any]:
    """Conservatively compare reported bounds, preserving all historical gates."""
    saved = interval_comparison(left, right, comparison_context_sha256=comparison_context_sha256,
                                require_matching_coverage_policy=require_matching_coverage_policy,
                                require_matching_weight_audit=require_matching_weight_audit)
    a, b = _rounding_interval(left), _rounding_interval(right)
    relation, reason = saved["relation"], saved["reason"]
    if relation in {"LEFT_ABOVE", "RIGHT_ABOVE"}:
        separated = (a["lower"] > b["upper"] if relation == "LEFT_ABOVE"
                     else b["lower"] > a["upper"])
        if not separated:
            relation, reason = "INCONCLUSIVE", "rounding_enclosures_overlap_or_touch"
    return {"policy": ("four_decimal_rounding_comparison_weight_audit_v1" if require_matching_weight_audit
                       else "four_decimal_rounding_comparison_matching_coverage_v1"
                       if require_matching_coverage_policy else "four_decimal_rounding_comparison_v1"),
            "assumption": "final_bounds_rounded_to_four_decimals_by_cwr_scorer",
            "left_unrounded_interval_enclosure": a, "right_unrounded_interval_enclosure": b,
            "relation": relation, "reason": reason, "reported_comparison": saved}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--explain-deductions", action="store_true",
                        help="Show saved base, deductions, implicated NOs and zero-floor effect for each report")
    parser.add_argument("--explain", action="store_true", help="Describe differing report-visible fields with --compare")
    parser.add_argument("--explain-questions", action="store_true", help="List report-visible question differences with --compare")
    parser.add_argument("--explain-support", action="store_true", help="Describe differing assessed support with --compare")
    parser.add_argument("--threshold", type=float)
    parser.add_argument("--rounding-aware", action="store_true", help="Add conservative four-decimal rounding enclosures")
    parser.add_argument("--comparison-context-sha256", help="Caller attests both reports share this frozen context")
    parser.add_argument("--require-matching-coverage-policy", action="store_true",
                        help="Require matching supported coverage policies, interpreting absent metadata as historical")
    parser.add_argument("--require-matching-weight-audit", action="store_true",
                        help="Require matching effective adjustments in both saved weight profiles")
    args = parser.parse_args(argv)
    try:
        report_bytes = args.report.read_bytes()
        report = json.loads(report_bytes)
        output = {
            "report_sha256": hashlib.sha256(report_bytes).hexdigest(),
            "readiness": decision_readiness(report, threshold=args.threshold,
                                             explain_deductions=args.explain_deductions),
        }
        if args.rounding_aware:
            output["rounding_aware_readiness"] = rounding_aware_readiness(report, threshold=args.threshold)
        if args.compare:
            other_bytes = args.compare.read_bytes()
            other = json.loads(other_bytes)
            output["comparison_report_sha256"] = hashlib.sha256(other_bytes).hexdigest()
            output["comparison_readiness"] = decision_readiness(
                other, threshold=args.threshold, explain_deductions=args.explain_deductions)
            output["comparison"] = interval_comparison(
                report, other, comparison_context_sha256=args.comparison_context_sha256,
                require_matching_coverage_policy=args.require_matching_coverage_policy,
                require_matching_weight_audit=args.require_matching_weight_audit,
            )
            if args.rounding_aware:
                output["rounding_aware_comparison"] = rounding_aware_comparison(
                    report, other, comparison_context_sha256=args.comparison_context_sha256,
                    require_matching_coverage_policy=args.require_matching_coverage_policy,
                    require_matching_weight_audit=args.require_matching_weight_audit,
                )
            if args.explain:
                output["comparison_visible_differences"] = comparison_visible_differences(report, other)
            if args.explain_questions:
                output["comparison_question_differences"] = comparison_question_differences(report, other)
            if args.explain_support:
                output["comparison_assessed_support"] = comparison_assessed_support(report, other)
        elif args.require_matching_weight_audit:
            raise HBQError("--require-matching-weight-audit requires --compare")
        elif args.require_matching_coverage_policy:
            raise HBQError("--require-matching-coverage-policy requires --compare")
        elif args.explain:
            raise HBQError("--explain requires --compare")
        elif args.explain_questions:
            raise HBQError("--explain-questions requires --compare")
        elif args.explain_support:
            raise HBQError("--explain-support requires --compare")
        elif args.comparison_context_sha256:
            raise HBQError("--comparison-context-sha256 requires --compare")
    except (OSError, ValueError, HBQError) as error:
        parser.exit(2, f"decision readiness: {error}\n")
    print(json.dumps(output, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
