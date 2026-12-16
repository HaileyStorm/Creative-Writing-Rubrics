"""Analyze frozen Plot-guided predictions against their selected references."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
PLAN_SHA = "03ce57d62a207949af24cc56b48ef123f5ae75bec29dfe1cb0e949ad29a13375"
METHODS = ("direct", "direct_then_local", "direct_then_full", "direct_then_longer", "canonical", "longer")


def digest(raw):
    return sha256(raw).hexdigest()


def load(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError("Input bytes differ: " + path.name)
    return json.loads(raw)


def sign(x):
    return (x > 0) - (x < 0)


def choices(a, b):
    direct = sign(a["direct"] - b["direct"])
    def tie_break(key):
        if direct:
            return direct
        x, y = a[key], b[key]
        return 0 if x is None or y is None else sign(x - y)
    return {"direct": direct, "direct_then_local": tie_break("local"), "direct_then_full": tie_break("full"),
            "direct_then_longer": tie_break("words"), "canonical": sign(a["canonical"] - b["canonical"]),
            "longer": sign(a["words"] - b["words"])}


def pair_credit(prediction, human):
    return Fraction(1, 2) if prediction == 0 else Fraction(int(prediction == human))


def describe(values, low, high):
    return {"n": len(values), "distinct": len(set(values)), "floor": sum(x == low for x in values),
            "ceiling": sum(x == high for x in values), "near_floor": sum(x <= low + (high-low)/10 for x in values),
            "near_ceiling": sum(x >= high - (high-low)/10 for x in values)}


def local_and_full(score, expected):
    if score["status"] != "SCORED" or score["hard_gate_status"] != "VALID" or len(score["domains"]) != 1:
        raise ValueError("score ineligible")
    qs = score["domains"][0]["questions"]
    ids = [q["question_id"] for q in qs]
    if len(qs) != 7 or len(set(ids)) != 7:
        raise ValueError("question inventory differs")
    numerator = denominator = Fraction()
    local, found = None, 0
    for q in qs:
        is_local = q["question_id"].endswith(".local_sequence")
        found += is_local
        state = q["verdict"]
        if state not in ("YES", "NO"):
            if state not in ("CANNOT_ASSESS", "NOT_APPLICABLE"):
                raise ValueError("invalid verdict")
            continue
        confidence, weight = Fraction(str(q["confidence"])), Fraction(str(q["weight"]))
        if not 0 <= confidence <= 1 or weight <= 0:
            raise ValueError("invalid confidence")
        value = confidence if state == "YES" else 1-confidence
        numerator += weight*value
        denominator += weight
        if is_local:
            local = value
    if found != 1 or not denominator:
        raise ValueError("criterion missing")
    full = numerator/denominator
    if full != Fraction(expected):
        raise ValueError("full projection mismatch")
    return local, full


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study-root", type=Path, required=True)
    parser.add_argument("--scores-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--prediction-sha256", required=True)
    parser.add_argument("--reference-sha256", required=True)
    args = parser.parse_args()
    predictions = load(args.study_root / "predictions-v1.private.json", args.prediction_sha256)
    references = load(args.study_root / "references-v1.private.json", args.reference_sha256)
    if (predictions.get("policy") != "plotguided_local_followup_predictions_v1"
            or predictions.get("plan_sha256") != PLAN_SHA or references.get("plan_sha256") != PLAN_SHA
            or references.get("prediction_sha256") != args.prediction_sha256
            or predictions.get("reference_values_interpreted") is not False
            or predictions.get("completed_cases") != references.get("completed_cases")
            or len(predictions.get("rows", [])) != predictions.get("completed_cases")
            or len(references.get("rows", [])) != references.get("completed_cases")
            or predictions.get("run_status") != references.get("run_status")):
        raise ValueError("Freeze/reference binding differs")
    rows, missing = [], 40 - predictions["completed_cases"]
    for ordinal, (p, h) in enumerate(zip(predictions["rows"], references["rows"], strict=True), 1):
        if p["ordinal"] != ordinal or h["ordinal"] != ordinal or p["sourceKey"] != h["sourceKey"]:
            raise ValueError("Case identity differs")
        if p["direct"] is None or p["cwr"]["canonical"] is None or p["cwr"]["confidence_projection"] is None or h["human_mean"] is None:
            missing += 1
            continue
        score = load(args.scores_root / f"case-{ordinal:03d}/cwr/score.json", p["cwr"]["score_sha256"])
        local, full = local_and_full(score, p["cwr"]["confidence_projection"])
        rows.append({"direct": Fraction(str(p["direct"])), "canonical": Fraction(str(p["cwr"]["canonical"])),
                     "local": local, "full": full, "words": Fraction(p["words"]),
                     "human": Fraction(h["human_mean"]),
                     "author": None if h["author_model"] is None else Fraction(str(h["author_model"]))})
    if len(rows) + missing != 40:
        raise ValueError("Case accounting differs")
    counts = {key: Counter() for key in METHODS}
    credits = []
    reference_ties = direct_ties = 0
    local_tie_coverage = Counter()
    strict_direct_reversals = 0
    author_counts, author_pairs = Counter(), 0
    for a, b in combinations(rows, 2):
        human = sign(a["human"] - b["human"])
        if not human:
            reference_ties += 1
            continue
        values = choices(a, b)
        direct_ties += values["direct"] == 0
        if values["direct"] == 0:
            if a["local"] is None or b["local"] is None:
                local_tie_coverage["unavailable"] += 1
            elif values["direct_then_local"] == 0:
                local_tie_coverage["available_equal"] += 1
            else:
                local_tie_coverage["available_resolved"] += 1
        elif values["direct_then_local"] != values["direct"]:
            strict_direct_reversals += 1
        for name, value in values.items():
            counts[name]["tie" if value == 0 else "agree" if value == human else "oppose"] += 1
        credits.append({name: pair_credit(value, human) for name, value in values.items()})
        if a["author"] is not None and b["author"] is not None:
            value = sign(a["author"] - b["author"])
            author_counts["tie" if value == 0 else "agree" if value == human else "oppose"] += 1
            author_pairs += 1
    n = len(credits)
    if sum(local_tie_coverage.values()) != direct_ties or strict_direct_reversals:
        raise ValueError("Direct-tie coverage or preserved ordering differs")
    methods = {}
    for name, c in counts.items():
        if sum(c.values()) != n:
            raise ValueError("Pair accounting differs")
        credit = sum((x[name] for x in credits), Fraction()) / n if n else None
        methods[name] = {"agree": c["agree"], "tie": c["tie"], "oppose": c["oppose"],
                         "credit": None if credit is None else float(credit),
                         "credit_exact": None if credit is None else str(credit)}
    enough = len(rows) >= 30 and n >= 200
    primary = {k: Fraction(methods[k]["credit_exact"]) for k in METHODS} if n else {}
    passed = enough and primary["direct_then_local"] - primary["direct"] >= Fraction(3, 100) and primary["direct_then_local"] >= primary["direct_then_longer"]
    intervals = {}
    rng = Random(20261216)
    draws = {"direct": [], "direct_then_longer": []}
    for _ in range(2000 if len(rows) >= 2 else 0):
        sample = [rng.randrange(len(rows)) for _ in rows]
        diffs = {key: [] for key in draws}
        for i, j in combinations(sample, 2):
            if i == j:
                continue
            a, b = rows[i], rows[j]
            human = sign(a["human"] - b["human"])
            if not human:
                continue
            value = choices(a, b)
            for key in diffs:
                diffs[key].append(pair_credit(value["direct_then_local"], human) - pair_credit(value[key], human))
        for key, vals in diffs.items():
            if vals:
                draws[key].append(sum(vals, Fraction()) / len(vals))
    for key, vals in draws.items():
        vals.sort()
        intervals[key] = None if not vals else [float(vals[int((len(vals)-1)*0.025)]), float(vals[int((len(vals)-1)*0.975)])]
    author_credit = None if not author_pairs else Fraction(2*author_counts["agree"] + author_counts["tie"], 2*author_pairs)
    result = {"policy": "plotguided_local_followup_analysis_v1", "prediction_sha256": args.prediction_sha256,
              "reference_sha256": args.reference_sha256, "plan_sha256": PLAN_SHA, "run_status": predictions["run_status"],
              "planned_cases": 40, "usable_cases": len(rows), "missing_cases": missing, "planned_pairs": 780,
              "missing_pairs": 780 - len(rows)*(len(rows)-1)//2, "reference_ties": reference_ties,
              "strict_common_pairs": n, "direct_ties_on_strict_pairs": direct_ties,
              "local_tiebreak_on_strict_reference_direct_ties": {
                  "available_resolved": local_tie_coverage["available_resolved"],
                  "available_equal": local_tie_coverage["available_equal"],
                  "unavailable": local_tie_coverage["unavailable"]},
              "strict_direct_order_reversals": strict_direct_reversals, "methods": methods,
              "author_model_separate_support": {"cases": sum(x["author"] is not None for x in rows), "strict_pairs": author_pairs,
                  "agree": author_counts["agree"], "tie": author_counts["tie"], "oppose": author_counts["oppose"],
                  "credit": None if author_credit is None else float(author_credit)},
              "screen": "insufficient" if not enough else "passed" if passed else "failed",
              "bootstrap_95_percent_candidate_minus": intervals, "bootstrap_draws": 2000,
              "bootstrap_seed": 20261216,
              "scales": {"direct": describe([x["direct"] for x in rows], Fraction(0), Fraction(5)),
                         "canonical": describe([x["canonical"] for x in rows], Fraction(0), Fraction(100)),
                         "projection": describe([x["full"] for x in rows], Fraction(0), Fraction(1))},
              "limits": "Same-source follow-up after prior results; source answers earlier parsed; shared readers/stories, prior and training exposure, and construct differences remain. Not a promotion or independent-source confirmation."}
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    print(json.dumps({"aggregate_sha256": digest(raw), "usable_cases": len(rows), "strict_common_pairs": n,
                      "screen": result["screen"]}))


if __name__ == "__main__":
    main()
