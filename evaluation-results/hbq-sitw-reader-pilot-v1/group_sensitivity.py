"""Recount leave-one-prompt-group-out sensitivity from the retained analysis."""

import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path

SOURCE_SHA256 = "9fbf8b7937612a70a9e74d37c1684ad29b30f0d684c106ba7feef25e8cc4b343"
METHODS = ("cwr", "direct", "words")


def credit(group, method):
    n = group["common_evaluable_pairs"]
    m = group["methods"][method]
    if type(n) is not int or n <= 0:
        raise ValueError("invalid pair count")
    values = [m[k] for k in ("matches", "opposes", "ties")]
    if any(type(v) is not int or v < 0 for v in values) or sum(values) != n:
        raise ValueError("pair outcomes do not partition the group")
    value = Fraction(2 * m["matches"] + m["ties"], 2 * n)
    if not math.isclose(float(value), m["pair_credit"], abs_tol=1e-12):
        raise ValueError("saved group credit differs")
    return value


def summarize(axis):
    groups = [g for g in axis["groups"].values() if g["common_evaluable_pairs"] > 0]
    if len(groups) != axis["groups_with_evaluable_pairs"] or len(groups) < 2:
        raise ValueError("group count differs or cannot omit a group")
    scores = {m: [credit(g, m) for g in groups] for m in METHODS}
    for m, values in scores.items():
        if not math.isclose(float(sum(values) / len(values)), axis["equal_group_mean_credit"][m], abs_tol=1e-12):
            raise ValueError("saved mean differs")
    comparisons = {}
    for other in ("direct", "words"):
        differences = [a - b for a, b in zip(scores["cwr"], scores[other])]
        omitted = [(sum(differences) - d) / (len(differences) - 1) for d in differences]
        comparisons[other] = {
            "full_difference": float(sum(differences) / len(differences)),
            "leave_one_group_out_min": float(min(omitted)),
            "leave_one_group_out_max": float(max(omitted)),
            "positive": sum(v > 0 for v in omitted),
            "zero": sum(v == 0 for v in omitted),
            "negative": sum(v < 0 for v in omitted),
        }
    return {"groups": len(groups), "comparisons": comparisons}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", type=Path, help="Privately retained original aggregate analysis")
    parser.add_argument("output", type=Path, help="New aggregate output; never overwrites")
    args = parser.parse_args()
    raw = args.analysis.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("analysis bytes do not match the published pilot")
    source = json.loads(raw)
    report = {
        "policy": "sitw_leave_one_prompt_group_out_v1",
        "source_analysis_sha256": SOURCE_SHA256,
        "axes": {name: summarize(axis) for name, axis in source["axes"].items()},
    }
    with args.output.open("x", encoding="utf-8", newline="\n") as file:
        json.dump(report, file, indent=2, sort_keys=True, allow_nan=False)
        file.write("\n")


if __name__ == "__main__":
    main()
