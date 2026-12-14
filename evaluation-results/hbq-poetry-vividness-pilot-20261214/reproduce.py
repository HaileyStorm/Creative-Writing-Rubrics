"""Recompute the poetry vividness pilot results from aggregate pair counts."""

import argparse
from fractions import Fraction
import hashlib
import json
from math import comb
from pathlib import Path

SOURCE_SHA256 = "9bb058ad35b679c805801cc3d35d808a34df183f4dee1f66ae5e978aa4b29b95"
METHODS = ("ordinal", "direct", "image_domain", "image_confidence", "whole_cwr", "direct_appeal")
COUNTS = ("correct", "ties", "reversed", "missing_pairs")


def project(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Unexpected retained source aggregate")
    source = json.loads(raw)
    aggregate = {key: source[key] for key in (
        "planned_poems", "planned_pairs", "strict_reference_pairs",
        "missing_reference_pairs", "tied_reference_pairs", "common_new_arm_pairs",
        "common_new_arm_scored_poems", "new_arm_ratings",
    )}
    aggregate["methods"] = {
        method: {key: source["methods_on_common_new_arm_pairs"][method][key] for key in COUNTS}
        for method in METHODS
    }
    aggregate["source_aggregate_sha256"] = SOURCE_SHA256
    return aggregate


def compute(aggregate):
    planned = aggregate["planned_poems"]
    pairs = aggregate["planned_pairs"]
    strict = aggregate["strict_reference_pairs"]
    comparable = aggregate["common_new_arm_pairs"]
    if (aggregate["source_aggregate_sha256"] != SOURCE_SHA256
            or pairs != comb(planned, 2)
            or strict + aggregate["missing_reference_pairs"] + aggregate["tied_reference_pairs"] != pairs
            or comparable != strict or aggregate["common_new_arm_scored_poems"] != planned):
        raise ValueError("Pair counts do not describe the complete matched panel")
    credits = {}
    for method in METHODS:
        row = aggregate["methods"][method]
        if (any(type(row[key]) is not int or row[key] < 0 for key in COUNTS)
                or sum(row[key] for key in COUNTS) != comparable or row["missing_pairs"] != 0):
            raise ValueError(f"Inconsistent pair counts for {method}")
        credits[method] = (row["correct"] + Fraction(row["ties"], 2)) / comparable
    for method, levels in (("ordinal", range(4)), ("direct", range(1, 8))):
        rating = aggregate["new_arm_ratings"][method]
        counts = rating["level_counts"]
        if (set(counts) != {str(x) for x in levels}
                or any(type(n) is not int or n < 0 for n in counts.values())
                or sum(counts.values()) != rating["scored_poems"]
                or rating["scored_poems"] != planned):
            raise ValueError(f"Inconsistent level counts for {method}")
    difference = credits["ordinal"] - credits["direct"]
    return {
        "credit": {method: float(credit) for method, credit in credits.items()},
        "credit_exact": {method: str(credit) for method, credit in credits.items()},
        "ordinal_minus_direct_exact": str(difference),
        "numerical_development_screen_met": (
            aggregate["common_new_arm_scored_poems"] >= 9 and difference >= Fraction(1, 20)
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Print the public aggregate from the retained source aggregate")
    args = parser.parse_args()
    if args.project:
        aggregate = project(args.project)
        compute(aggregate)
        print(json.dumps(aggregate, indent=2, sort_keys=True))
    else:
        aggregate = json.loads(Path(__file__).with_name("aggregate.json").read_bytes())
        print(json.dumps(compute(aggregate), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
