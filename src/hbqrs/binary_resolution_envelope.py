"""Prototype fixed-applicability binary-resolution envelopes for HBQ scores.

Uses the existing scorer on two hypothetical completions. These completions are
not evaluator verdicts. No reported score or previous receipt is modified.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

from hbqrs import core
from hbqrs.paths import bundles_path, registry_path
from hbqrs.strict_input import load_structured_input
from hbqrs.weights import materialize_weight_profile

POLICY = "binary_resolution_envelope_v1"


def envelope(modules: Sequence[dict[str, Any]], bundle: dict[str, Any],
             verdicts: Sequence[dict[str, Any]], *,
             task_contract: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Return score extrema when unknown states resolve only to YES or NO.

    Existing NOT_APPLICABLE states, model inputs, scoring code, and compiled
    bundle remain fixed. This says nothing about resolutions to NOT_APPLICABLE,
    hard-gate validity, model/human truth or unseen rubric/model uncertainty.
    Inputs must be unambiguous; malformed or duplicate records are rejected.
    """
    compiled = core.compile_bundle(modules, bundle, task_contract=task_contract)
    domains = bundle.get("domains", [])
    if len({d["domain_id"] for d in domains}) != len(domains):
        raise ValueError("duplicate domain identity")
    def nonnegative(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError("non-finite or negative scoring parameter")
    for domain in domains:
        nonnegative(domain["points"])
    for row in compiled["domain_questions"]:
        nonnegative(row["effective_weight"])
    for group in compiled["penalty_groups"]:
        nonnegative(group["cap_points"])
        for row in group["questions"]:
            nonnegative(row["effective_weight"])
    records = (compiled["domain_questions"] + compiled["hard_gates"]
               + compiled["supplemental_questions"]
               + [row for group in compiled["penalty_groups"] for row in group["questions"]])
    selected = {row["question"]["id"] for row in records}
    indexed = {}
    for row in verdicts:
        if not isinstance(row, dict):
            raise ValueError("verdict must be an object")
        qid, state = row.get("question_id"), row.get("verdict")
        if not isinstance(qid, str) or qid not in selected or qid in indexed or not isinstance(state, str) or state not in core.VERDICTS:
            raise ValueError("unknown, duplicate, or invalid verdict")
        indexed[qid] = dict(row)
    unknown = {qid for qid in selected if qid not in indexed or indexed[qid]["verdict"] == "CANNOT_ASSESS"}
    scores = {}
    for state, key in (("NO", "lower"), ("YES", "upper")):
        hypothetical = [dict(row) for row in indexed.values() if row["question_id"] not in unknown]
        hypothetical.extend({"question_id": qid, "verdict": state} for qid in sorted(unknown))
        result = core.score_bundle(modules, bundle, hypothetical, task_contract=task_contract)
        scores[key] = result["final_score"]["observed"]
    if (scores["lower"] is None) != (scores["upper"] is None):
        raise ValueError("inconsistent hypothetical score availability")
    if scores["lower"] is not None and scores["lower"] > scores["upper"]:
        raise ValueError("extrema are reversed; scoring assumptions do not hold")
    scored_ids = {row["question"]["id"] for row in compiled["domain_questions"]}
    scored_ids.update(row["question"]["id"] for group in compiled["penalty_groups"] for row in group["questions"])
    return {"policy": POLICY, "score": scores, "unresolved_questions": len(unknown),
            "unresolved_score_questions": len(unknown & scored_ids),
            "assumption": "all unresolved verdicts resolve to YES or NO; NOT_APPLICABLE states stay fixed",
            "limitations": "Hypothetical score only; not validity, a confidence interval, a new verdict or a quality guarantee."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", help="Existing bundle ID")
    parser.add_argument("verdicts", type=Path, help="Existing verdict file")
    parser.add_argument("--task-contract", type=Path)
    parser.add_argument("--weight-profile", type=Path)
    args = parser.parse_args()
    try:
        value, verdict_input = load_structured_input(args.verdicts)
        rows = core._normalize_verdict_records(value, reject_conflicting_compact_ids=True)
        contract, contract_input = (None, None) if args.task_contract is None else load_structured_input(args.task_contract)
        if args.task_contract is not None and not isinstance(contract, Mapping):
            raise ValueError("task contract must be an object")
        profile, profile_input = (None, None) if args.weight_profile is None else load_structured_input(args.weight_profile)
        if args.weight_profile is not None and not isinstance(profile, Mapping):
            raise ValueError("weight profile must be an object")
        modules = core.load_modules(registry_path())
        bundle = core.resolve_bundle(core.load_bundles(bundles_path()), args.bundle)
        if profile is not None:
            modules, bundle, _ = materialize_weight_profile(modules, bundle, profile)
        result = envelope(modules, bundle, rows, task_contract=contract)
        result["inputs"] = {"bundle_id": args.bundle, "verdicts_file_sha256": verdict_input["sha256"],
                            "structured_input_policy": verdict_input["policy"]}
        if contract_input is not None:
            result["inputs"]["task_contract_file_sha256"] = contract_input["sha256"]
        if profile_input is not None:
            result["inputs"]["weight_profile_file_sha256"] = profile_input["sha256"]
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError) as error:
        parser.exit(2, f"binary resolution envelope: {error}\n")


if __name__ == "__main__":
    main()
