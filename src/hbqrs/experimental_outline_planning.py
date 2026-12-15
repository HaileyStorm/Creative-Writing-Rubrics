"""Interpret an experimental outline score using its four-domain study rule.

This does not change or authenticate the original score report, determine whether
the input is an appropriate outline, or establish human alignment.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Mapping

from .core import HBQError
from .strict_input import load_structured_input

POLICY = "experimental_outline_planning_eligibility_v1"
BUNDLE_ID = "experimental.unspecified_outline_planning_v1"
DOMAIN_POINTS = {"task": 12.5, "skeleton": 37.5, "causality": 28.125, "arcs": 21.875}


def _number(value: Any, label: str, low: float, high: float) -> float:
    if type(value) not in (int, float) or not low <= value <= high or not math.isfinite(value):
        raise ValueError(f"{label} must be a finite number between {low} and {high}")
    return float(value)


def interpret(report: Mapping[str, Any]) -> dict[str, Any]:
    """Return an eligible score only when the reported study conditions hold."""
    if report.get("bundle_id") != BUNDLE_ID or type(report.get("bundle_version")) is not int or report["bundle_version"] != 1:
        raise ValueError("expected version 1 of the experimental outline-planning bundle")
    status = report.get("status")
    gate = report.get("hard_gate_status")
    if status not in ("SCORED", "PROVISIONAL", "INELIGIBLE", "UNRESOLVED") or gate not in ("VALID", "INVALID", "UNRESOLVED"):
        raise ValueError("unsupported score or hard-gate status")
    coverage = _number(report.get("coverage"), "reported coverage", 0, 1)
    domains = report.get("domains")
    if not isinstance(domains, list) or len(domains) != len(DOMAIN_POINTS):
        raise ValueError("expected exactly the four outline-planning domains")
    found: dict[str, Mapping[str, Any]] = {}
    for domain in domains:
        if not isinstance(domain, Mapping):
            raise ValueError("invalid domain")
        name = domain.get("domain_id")
        if not isinstance(name, str) or name not in DOMAIN_POINTS or name in found:
            raise ValueError("unexpected or repeated domain")
        if _number(domain.get("nominal_points"), "nominal points", 0, 100) != DOMAIN_POINTS[name]:
            raise ValueError("domain points differ from the experimental bundle")
        if type(domain.get("active")) is not bool or not isinstance(domain.get("score"), Mapping):
            raise ValueError("invalid domain activity or score")
        found[name] = domain

    reasons = []
    if status != "SCORED":
        reasons.append("report_not_scored")
    if gate != "VALID":
        reasons.append("hard_gates_not_valid")
    if coverage < 0.90:
        reasons.append("reported_coverage_below_0.90")
    for name in DOMAIN_POINTS:
        domain = found[name]
        if not domain["active"]:
            reasons.append(f"inactive_domain:{name}")
        observed = domain["score"].get("observed")
        if observed is None:
            reasons.append(f"unobserved_domain:{name}")
        else:
            _number(observed, f"{name} observed score", 0, DOMAIN_POINTS[name])

    final = report.get("final_score")
    if not isinstance(final, Mapping):
        raise ValueError("final score is missing")
    observed = final.get("observed")
    if observed is None:
        reasons.append("unobserved_final_score")
        score = None
    else:
        score = _number(observed, "observed final score", 0, 100)
    return {
        "policy": POLICY,
        "eligible": not reasons,
        "score": score if not reasons else None,
        "reported_coverage": coverage,
        "reasons": reasons,
        "limitations": (
            "Experimental outline-planning feature only. This checks reported fields; "
            "it does not authenticate inputs, establish task suitability, or validate human alignment."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("score_report", type=Path, help="Existing experimental outline score report in JSON or YAML")
    args = parser.parse_args()
    try:
        report, source = load_structured_input(args.score_report)
        if not isinstance(report, Mapping):
            raise ValueError("score report must be an object")
        result = interpret(report)
        result["input_sha256"] = source["sha256"]
        print(json.dumps(result, indent=2, allow_nan=False))
    except (HBQError, ValueError, OSError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
