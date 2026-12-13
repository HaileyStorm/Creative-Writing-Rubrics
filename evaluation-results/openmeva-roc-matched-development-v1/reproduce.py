"""Recompute OpenMEVA ROC development results from group-level counts."""
from fractions import Fraction
import json
from pathlib import Path


def summarize(block):
    rows = block["groups"]
    columns = ("planned", "missing_reference", "reference_ties", "missing_prediction", "evaluable")
    totals = dict.fromkeys(columns, 0)
    denominators = []
    methods = {}
    for row in rows:
        counts = row["pair_counts"]
        if len(counts) != len(columns) or any(type(x) is not int or x < 0 for x in counts):
            raise ValueError("Invalid opening counts")
        size = counts[-1]
        if counts[0] != sum(counts[1:]) or not size:
            raise ValueError("Opening counts do not partition")
        for key, count in zip(columns, counts, strict=True):
            totals[key] += count
        denominators.append(size)
        if methods and row["methods"].keys() != methods.keys():
            raise ValueError("Methods differ across openings")
        for name, (matches, ties, opposite) in row["methods"].items():
            if any(type(x) is not int or x < 0 for x in (matches, ties, opposite)) or matches + ties + opposite != size:
                raise ValueError("Method counts do not partition")
            tally = methods.setdefault(name, [0, 0, 0, Fraction()])
            tally[0] += matches
            tally[1] += ties
            tally[2] += opposite
            tally[3] += Fraction(2 * matches + ties, 2 * size)
    means = {name: count[3] / len(rows) for name, count in methods.items()}
    result = {
        "pairs": totals,
        "opening_denominators": denominators,
        "methods": {
            name: {"matches": count[0], "ties": count[1], "opposite": count[2],
                   "equal_opening_mean_credit": float(means[name])}
            for name, count in methods.items()
        },
    }
    if "candidate" in means:
        result["candidate_minus_cwr"] = float(means["candidate"] - means["cwr"])
    return result


def main():
    data = json.loads(Path(__file__).with_name("aggregate-counts.json").read_text(encoding="utf-8"))
    blocks = ("primary", "candidate_two_arm", "candidate_four_method")
    results = {name: summarize(data[name]) for name in blocks}
    availability = data["availability"]
    primary = results["primary"]["pairs"]
    if (primary["planned"] != availability["planned_pairs"] or
            primary["missing_reference"] != availability["missing_reference_pairs"] or
            primary["reference_ties"] != availability["reference_ties"] or
            primary["missing_prediction"] != availability["combined_missing_prediction_pairs"] or
            primary["evaluable"] != availability["common_evaluable_pairs"]):
        raise ValueError("Primary and availability counts differ")
    print(json.dumps({
        **results,
        "study": data["study"],
        "availability": availability,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
