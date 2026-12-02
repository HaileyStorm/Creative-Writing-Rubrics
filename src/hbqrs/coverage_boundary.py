"""Opt-in exact decimal coverage decisions; the historical float scorer is unchanged."""
from __future__ import annotations

from fractions import Fraction
import hashlib
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

from . import core

HISTORICAL = "historical_float_v1"
EXACT = "decimal_coverage_v1"
POLICIES = (HISTORICAL, EXACT)


def binding() -> dict[str, str]:
    return {"policy": EXACT, "implementation_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


def resolve_policy(requested: str | None, prior: Mapping[str, Any] | None) -> str:
    if requested is not None and requested not in POLICIES:
        raise core.HBQError("Unsupported coverage threshold policy")
    if prior is None:
        return requested or HISTORICAL
    recorded = prior.get("coverage_threshold")
    if "coverage_threshold" not in prior:
        policy = HISTORICAL
    elif recorded == binding():
        policy = EXACT
    else:
        raise core.HBQError("Cannot resume: coverage threshold policy or implementation changed")
    if requested is not None and requested != policy:
        raise core.HBQError("Cannot resume: coverage threshold policy changed")
    return policy


def _number(value: Any) -> Fraction:
    # Match compilation's finite float input conversion, then interpret its
    # shortest decimal spelling exactly. Products and sums below are rational.
    number = float(value)
    if not math.isfinite(number):
        raise core.HBQError("Nonfinite coverage operand")
    return Fraction(str(number))


def _ratio(value: Fraction) -> dict[str, int]:
    return {"numerator": value.numerator, "denominator": value.denominator}


def apply_policy(report: dict[str, Any], modules: Sequence[dict[str, Any]], bundle: dict[str, Any],
                 *, task_contract: Mapping[str, Any] | None = None,
                 policy: str = HISTORICAL) -> dict[str, Any]:
    """Change only the threshold decision under an explicitly named policy.

    Use effective states emitted by the scorer (including ladder enforcement),
    original finite numeric factors, and the compiler's actual selected leaves.
    No rounded report weights or rounded displayed coverage enter the decision.
    """
    if policy not in POLICIES:
        raise core.HBQError("Unsupported coverage threshold policy")
    if policy == HISTORICAL:
        return report
    compiled = core.compile_bundle(modules, bundle, task_contract=task_contract)
    selected = {(str(record["module_id"]), id(record["question"]), tuple(record["group_ids"]))
                for record in compiled["domain_questions"]}
    selected_modules = {key[0] for key in selected}
    weights: dict[tuple[str, int, tuple[str, ...]], Fraction] = {}

    def walk(module_id: str, nodes: Sequence[dict[str, Any]], parent: Fraction,
             ancestors: tuple[str, ...] = ()) -> None:
        for node in nodes:
            if node.get("type") == "question":
                key = (module_id, id(node), ancestors)
                if key in selected:
                    weights[key] = parent * _number(node["weight"])
            elif node.get("type") == "group":
                walk(module_id, node.get("children", []), parent * _number(node.get("weight", 1.0)),
                     (*ancestors, str(node.get("id", ""))))

    for module in modules:
        if str(module["module_id"]) in selected_modules:
            walk(str(module["module_id"]), module.get("tree", []), Fraction(1))
    states = {(domain["domain_id"], question["question_id"]): question["verdict"]
              for domain in report["domains"] for question in domain["questions"]}
    applicable: dict[str, Fraction] = {}
    assessed: dict[str, Fraction] = {}
    for record in compiled["domain_questions"]:
        domain = str(record["domain_id"])
        state = states[(domain, record["question"]["id"])]
        leaf = record["question"]
        # Dynamic task-contract goals are compiler-created leaves (no ancestor groups).
        key = (str(record["module_id"]), id(leaf), tuple(record["group_ids"]))
        leaf_weight = (weights[key] if key in weights else
                       _number(leaf["weight"]) * _number(record["group_weight"]))
        weight = leaf_weight * _number(record["component_weight"])
        if state != "NOT_APPLICABLE":
            applicable[domain] = applicable.get(domain, Fraction(0)) + weight
            if state in {"YES", "NO"}:
                assessed[domain] = assessed.get(domain, Fraction(0)) + weight
    active = Fraction(0)
    mass = Fraction(0)
    for domain in bundle.get("domains", []):
        key = str(domain["domain_id"])
        if applicable.get(key, 0) > 0:
            points = _number(domain.get("points", 0))
            active += points
            mass += points * assessed.get(key, Fraction(0)) / applicable[key]
    coverage = mass / active if active else Fraction(0)
    minimum = _number(bundle.get("coverage_policy", {}).get("minimum_weighted_coverage", 0.0))
    meets = coverage >= minimum
    historical_status = report["status"]
    # Eligibility and absent observed scores retain their original precedence.
    if report["hard_gate_status"] == "VALID" and report["base_score"]["observed"] is not None:
        report["status"] = "SCORED" if meets else str(bundle.get("coverage_policy", {}).get("below_threshold_status", "PROVISIONAL"))
    report["coverage_decision"] = {"policy": EXACT, "coverage": _ratio(coverage),
                                   "minimum": _ratio(minimum), "meets_minimum": meets,
                                   "historical_status": historical_status}
    return report
