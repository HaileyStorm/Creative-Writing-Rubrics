"""Stress-test the completed SITW liking comparison with its two saved rows.

All sensitivity calculations retain the original common strict-mean pair set.
Only the already-opened 18 selected stories' liking values are interpreted.
"""
import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import io
from itertools import combinations, product
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = None
PINS = {
    "rated-pilot-predictions-freeze-v1.json": "d006098e1ce8faae6d04381f70e4fc203c48a6db88c4060f597226efd0e6453f",
    "ratings-source-a244.csv": "a244cf3157ed76f1cc48917d5c92af953ce79ef2774f2223b724248741f935dd",
    "rated-pilot-analysis-v1.json": "9fbf8b7937612a70a9e74d37c1684ad29b30f0d684c106ba7feef25e8cc4b343",
}
METHODS = "cwr", "direct", "words"
COMPARATORS = "direct", "words"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(name):
    data = (SOURCE / name).read_bytes()
    if sha(data) != PINS[name]:
        raise ValueError(f"Changed source: {name}")
    return data


def direction(a, b):
    return (a > b) - (a < b)


def doubled_credit(pred, ref):
    # Reference ties under stress are neutral: every method gets half credit.
    return 1 if not pred or not ref else 2 * (pred == ref)


def source_ratings(raw, cases):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    required = {"AssignmentId", "RaterId", "story_id", "story", "story_data_type",
                "story_writing_setup", "like"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("Source columns differ")
    wanted = {case["story_id"]: case for case in cases}
    if len(wanted) != 18:
        raise ValueError("Selected story membership differs")
    hits = defaultdict(list)
    for row in reader:
        case = wanted.get(row["story_id"])
        if case is None:
            continue
        if (sha(row["story"].encode("utf-8")) != case["story_sha256"]
                or row["story_data_type"] != case["prompt_type"]
                or row["story_writing_setup"] != case["writing_setup"]):
            raise ValueError("Selected source text or scope differs")
        value = row["like"].strip()
        if value not in {"1", "2", "3", "4", "5", "6", "7"}:
            raise ValueError("Invalid selected liking value")
        hits[case["story_id"]].append((row["AssignmentId"], row["RaterId"], int(value)))
    result = {}
    for story_id, case in wanted.items():
        rows = hits[story_id]
        if (len(rows) != 2 or case["source_rating_rows"] != 2
                or any(not a or not r for a, r, _ in rows)
                or len({a for a, _, _ in rows}) != 2 or len({r for _, r, _ in rows}) != 2):
            raise ValueError("Expected two distinct source labels and assignments for each story")
        result[story_id] = tuple(value for _, _, value in rows)
    return result


def predictions(case):
    direct = case["direct"]
    vals = (case["cwr"], None if direct is None else direct["liking"], case["words"])
    if (vals[0] is not None and
            (type(vals[0]) not in (int, float) or not math.isfinite(vals[0]) or not 0 <= vals[0] <= 100)):
        raise ValueError("CWR prediction differs")
    if vals[1] is not None and (type(vals[1]) is not int or not 1 <= vals[1] <= 7):
        raise ValueError("Direct prediction differs")
    if type(vals[2]) is not int or vals[2] <= 0:
        raise ValueError("Length prediction differs")
    return vals


def group_pairs(cases, ratings, saved):
    counts = Counter()
    credit = {m: Counter() for m in METHODS}
    pairs = []
    for i, j in combinations(range(len(cases)), 2):
        a, b = cases[i], cases[j]
        counts["planned_pairs"] += 1
        ref = direction(sum(ratings[a["story_id"]]), sum(ratings[b["story_id"]]))
        if not ref:
            counts["reference_ties"] += 1
            continue
        pa, pb = predictions(a), predictions(b)
        if None in pa or None in pb:
            counts["missing_prediction_pairs"] += 1
            continue
        counts["common_evaluable_pairs"] += 1
        preds = tuple(direction(x, y) for x, y in zip(pa, pb, strict=True))
        for method, pred in zip(METHODS, preds, strict=True):
            credit[method]["ties" if not pred else "matches" if pred == ref else "opposes"] += 1
        pairs.append((i, j, ref, preds))
    for field in ("planned_pairs", "reference_ties", "missing_reference_pairs",
                  "missing_prediction_pairs", "common_evaluable_pairs"):
        if counts[field] != saved[field]:
            raise ValueError("Saved pair partition differs")
    for method, values in credit.items():
        for field in ("matches", "opposes", "ties"):
            if values[field] != saved["methods"][method][field]:
                raise ValueError("Saved pair credits differ")
    return counts, pairs


def study(cases, ratings, saved):
    groups = defaultdict(list)
    for case in cases:
        groups[case["prompt_type"]].append(case)
    if len(cases) != 18 or sorted(map(len, groups.values())) != [2, 4, 4, 4, 4]:
        raise ValueError("Prompt membership differs")
    if set(groups) != set(saved["groups"]):
        raise ValueError("Saved prompt membership differs")

    counts, stability = Counter(), Counter()
    stable_pooled = Counter()
    stable_means = defaultdict(list)
    stress = defaultdict(list)
    mean_contrast = defaultdict(list)
    panel_count = 1
    for name, items in groups.items():
        group_counts, pairs = group_pairs(items, ratings, saved["groups"][name])
        counts.update(group_counts)
        if not pairs:
            continue
        choice = [ratings[c["story_id"]] for c in items]
        stable = []
        for i, j, ref, preds in pairs:
            alternatives = {direction(a, b) for a, b in product(choice[i], choice[j])}
            tie, reversal = 0 in alternatives, -ref in alternatives
            if not tie and not reversal:
                if alternatives != {ref}:
                    raise ValueError("Stable direction differs")
                stability["strict_direction_always_preserved"] += 1
                stable.append((ref, preds))
            else:
                stability["tie_and_reversal" if tie and reversal else
                          "tie_only" if tie else "reversal_only"] += 1
        if stable:
            for k, method in enumerate(METHODS):
                score = sum(doubled_credit(preds[k], ref) for ref, preds in stable)
                stable_pooled[method] += score
                stable_means[method].append(Fraction(score, 2 * len(stable)))

        def deltas(values):
            totals = [0, 0, 0]
            for i, j, _, preds in pairs:
                ref = direction(values[i], values[j])
                for k, pred in enumerate(preds):
                    totals[k] += doubled_credit(pred, ref)
            return [Fraction(totals[0] - x, 2 * len(pairs)) for x in totals[1:]]

        panel_count *= 2 ** len(items)
        group_extrema = list(zip(*(deltas(values) for values in product(*choice)), strict=True))
        means = [sum(values) for values in choice]  # sums and means give the same signs
        for other, choices, estimate in zip(COMPARATORS, group_extrema, deltas(means), strict=True):
            stress[other].append((min(choices), max(choices)))
            mean_contrast[other].append(estimate)

    n = counts["common_evaluable_pairs"]
    k = stability["strict_direction_always_preserved"]
    eligible_groups = len(stress[COMPARATORS[0]])
    if (counts["planned_pairs"] != 25 or n != 20 or sum(stability.values()) != n
            or eligible_groups != saved["groups_with_evaluable_pairs"]):
        raise ValueError("Primary liking denominator differs")

    def f(x):
        return {"exact": str(x), "decimal": float(x)}

    contrast = {}
    for other in COMPARATORS:
        center = sum(mean_contrast[other], Fraction()) / eligible_groups
        expected = saved["equal_group_mean_credit"]["cwr"] - saved["equal_group_mean_credit"][other]
        if not math.isclose(float(center), expected, abs_tol=1e-12):
            raise ValueError("Saved equal-group contrast differs")
        lo = sum((a for a, _ in stress[other]), Fraction()) / eligible_groups
        hi = sum((b for _, b in stress[other]), Fraction()) / eligible_groups
        # Prompt groups are disjoint in stories and their weights/denominators
        # stay fixed. Each extremum can therefore concatenate group extrema.
        contrast[f"cwr_minus_{other}"] = {
            "original_mean_rating_reference": f(center),
            "one_saved_rating_per_story_min": f(lo),
            "one_saved_rating_per_story_max": f(hi),
        }
    return {
        "primary_pair_partition": dict(counts),
        "pair_reference_stability": {
            s: stability[s] for s in ("strict_direction_always_preserved", "tie_only",
                                      "reversal_only", "tie_and_reversal")
        },
        "possible_tie_pairs": stability["tie_only"] + stability["tie_and_reversal"],
        "possible_reversal_pairs": stability["reversal_only"] + stability["tie_and_reversal"],
        "stable_subset": {
            "pairs": k,
            "groups": len(stable_means["cwr"]),
            "equal_group_credit": {
                m: f(sum(stable_means[m], Fraction()) / len(stable_means[m]))
                if stable_means[m] else None for m in METHODS
            },
            "pooled_pair_credit": {m: f(Fraction(stable_pooled[m], 2 * k)) if k else None
                                   for m in METHODS},
        },
        "coherent_stress": {
            "groups": eligible_groups,
            "retained_pairs_per_panel": n,
            "row_choice_patterns_including_equal_values": panel_count,
            "equal_group_paired_difference_extrema": contrast,
        },
    }


def main():
    global SOURCE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study_root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    SOURCE = args.study_root
    freeze = json.loads(read("rated-pilot-predictions-freeze-v1.json"))
    old = json.loads(read("rated-pilot-analysis-v1.json"))
    if (freeze["policy"] != "sitw_rated_prediction_freeze_v1" or freeze["completed"] != 18
            or old["freeze_sha256"] != PINS["rated-pilot-predictions-freeze-v1.json"]
            or old["reference_sha256"] != PINS["ratings-source-a244.csv"]):
        raise ValueError("Original analysis binding differs")
    ratings = source_ratings(read("ratings-source-a244.csv"), freeze["cases"])
    data = {
        "policy": "sitw_liking_reference_choice_sensitivity_v1",
        "inputs_sha256": PINS,
        "results": study(freeze["cases"], ratings, old["axes"]["liking"]),
        "limitations": [
            "Only the 20 original strict-mean pairs with predictions from all three methods are stressed.",
            "Retain a single one-of-two recorded rating choice per story across every pair in a panel; source rater labels do not establish identity or a matched-reader design.",
            "Stress reference ties stay in the fixed denominator and give all methods half credit, so their paired difference is zero.",
            "Panel extrema are deterministic sensitivity to recorded choices, not a confidence interval, sampling distribution, population claim or human reliability ceiling.",
            "Cases and pairs share openings and may reuse readers. Results use prior-opened development data.",
            "The CSV is parsed in process; liking values are interpreted only for the 18 selected stories. No identifiers, prose, ratings or selected pair identities are written.",
        ],
    }
    raw = (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as fobj:
        fobj.write(raw)
    print(json.dumps({"sha256": sha(raw), "results": data["results"]}, sort_keys=True))


if __name__ == "__main__":
    main()
