"""Aggregate sensitivity of frozen Chiang–Lee results to rating variation.

Uses only the already selected local predictions and reference projection. The
three by three cross-story comparisons do not assume stable rater ordering.
"""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path

PREDICTION = "01d9e84738c5a9626be2092ced2b5b61385f6efee8916068d8b0c75bcc86753a"
REFERENCE = "40f0337ba1f084a003c06cbae41cb1998d4354da48cfc4309b1214c69e4eaed0"


def load(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"input changed: {path.name}")
    return json.loads(raw)


def sign(a, b):
    return (a > b) - (a < b)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path, help="directory containing the two frozen private projections")
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    predictions = load(args.source / "predictions-v1.private.json", PREDICTION)
    references = load(args.source / "references-v1.private.json", REFERENCE)
    if references.get("prediction_sha256") != PREDICTION:
        raise ValueError("prediction binding differs")
    refs = {}
    for row in references["rows"]:
        key = (row["prompt_group_sha256"], row["story_sha256"])
        ratings = row["cohesion_ratings"]
        if key in refs or not isinstance(ratings, list) or len(ratings) != 3 or any(type(x) is not int or not 1 <= x <= 5 for x in ratings):
            raise ValueError("invalid reference projection")
        refs[key] = ratings
    groups = defaultdict(list)
    spans, gaps = Counter(), Counter()
    for row in predictions["rows"]:
        key = (row["prompt_group_sha256"], row["story_sha256"])
        ratings = refs.pop(key)
        spans[max(ratings) - min(ratings)] += 1
        for i in range(3):
            for j in range(i + 1, 3):
                gaps[abs(ratings[i] - ratings[j])] += 1
        groups[key[0]].append({"ratings": ratings,
                              "direct": Fraction(str(row["direct"])),
                              "canonical": Fraction(str(row["cwr"]["canonical"])),
                              "length": row["words"]})
    if refs or len(predictions["rows"]) != 48 or len(groups) != 24 or any(len(g) != 2 for g in groups.values()):
        raise ValueError("incomplete or mismatched pair structure")
    methods = ("canonical", "direct", "length")
    counts = {scope: {method: Counter(agree=0, model_tie=0, oppose=0) for method in methods}
              for scope in ("all", "strict_mean", "tied_mean")}
    slot_totals = {scope: Counter(reference_tie=0, strict=0, groups=0) for scope in counts}
    partitions, mean_comparison = Counter(), {m: Counter(agree=0, model_tie=0, oppose=0) for m in methods}
    for a, b in groups.values():
        human_mean = sign(sum(a["ratings"]), sum(b["ratings"]))
        scope = "strict_mean" if human_mean else "tied_mean"
        orders = {m: sign(a[m], b[m]) for m in methods}
        for scope_name in ("all", scope):
            slot_totals[scope_name]["groups"] += 1
        if human_mean:
            for method, order in orders.items():
                mean_comparison[method]["model_tie" if not order else "agree" if order == human_mean else "oppose"] += 1
        directions = [sign(x, y) for x in a["ratings"] for y in b["ratings"]]
        strict = set(directions) - {0}
        category = ("strict_both_directions" if len(strict) == 2 else
                    "all_nine_strict_same_direction" if strict and 0 not in directions else
                    "one_strict_direction_with_ties" if strict else "all_tied")
        partitions[category] += 1
        for direction in directions:
            for scope_name in ("all", scope):
                if not direction:
                    slot_totals[scope_name]["reference_tie"] += 1
                    continue
                slot_totals[scope_name]["strict"] += 1
                for method, order in orders.items():
                    counts[scope_name][method]["model_tie" if not order else "agree" if order == direction else "oppose"] += 1
    output = {
        "policy": "chiang_teacher_rating_sensitivity_v1",
        "input_sha256": {"predictions": PREDICTION, "references": REFERENCE},
        "story_count": 48, "prompt_group_count": 24,
        "within_story_rating_span_histogram": dict(sorted(spans.items())),
        "within_story_rater_pair_absolute_gap_histogram": dict(sorted(gaps.items())),
        "cross_story_group_pattern": dict(sorted(partitions.items())),
        "mean_strict_group_comparison": mean_comparison,
        "cross_story_rating_pairs": {s: {**dict(slot_totals[s]), "methods": counts[s]} for s in counts},
        "limitations": "Three-by-three comparisons are cross-story rating-value pairs, not identified same-teacher judgments or independent observations. Cohort, teachers and prompts are shared; this is descriptive sensitivity, not independent confirmation or an upper bound on model performance."
    }
    raw = (json.dumps(output, sort_keys=True, indent=2) + "\n").encode("utf-8")
    with args.output.open("xb") as stream:
        stream.write(raw)
    print(json.dumps({"output_sha256": hashlib.sha256(raw).hexdigest(), "groups": len(groups)}))


if __name__ == "__main__":
    main()
