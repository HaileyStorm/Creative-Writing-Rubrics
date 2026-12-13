"""Recompute the IDEST common-pair comparison from aggregate counts only."""
from fractions import Fraction
import json
from math import comb
from pathlib import Path


def summarize(data):
    counts = data["counts"]
    planned = counts["planned_cases"]
    common = counts["common_cases"]
    reference_ties = counts["reference_ties"]
    if not (0 <= common <= planned and 0 <= reference_ties <= comb(common, 2)):
        raise ValueError("Invalid case counts or reference ties")
    planned_pairs = comb(planned, 2)
    common_pairs = comb(common, 2)
    strict_pairs = common_pairs - reference_ties
    if not strict_pairs:
        raise ValueError("No comparable pairs")
    methods = {}
    for name, row in data["methods"].items():
        wins, ties, losses = (row[k] for k in ("matches", "ties", "opposite"))
        if any(type(v) is not int or v < 0 for v in (wins, ties, losses)) or wins + ties + losses != strict_pairs:
            raise ValueError(f"{name}: outcomes do not partition the common strict pairs")
        methods[name] = {
            **row,
            "pair_credit": float(Fraction(2 * wins + ties, 2 * strict_pairs)),
            "predicted_tie_fraction": float(Fraction(ties, strict_pairs)),
        }
    return {
        "planned_cases": planned,
        "common_cases": common,
        "missing_cases": planned - common,
        "planned_pairs": planned_pairs,
        "excluded_incomplete_pairs": planned_pairs - common_pairs,
        "common_pairs_before_reference_ties": common_pairs,
        "reference_ties": reference_ties,
        "strict_pairs": strict_pairs,
        "methods": methods,
        "reported_score_summaries": data["reported_score_summaries"],
    }


if __name__ == "__main__":
    source = Path(__file__).with_name("aggregate-counts.json")
    print(json.dumps(summarize(json.loads(source.read_text(encoding="utf-8"))), indent=2, sort_keys=True))
