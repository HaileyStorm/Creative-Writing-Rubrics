"""Exact OpenMEVA rank-completion sensitivity from two already-opened aggregates."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

FREEZE = "a48b193c5c9d83e8700c515f300c99ad9254d6115f2775c6b901010afe8235d4"
REFERENCE = "1429c8a56bc640167e6ba91d2b2f60fc004c05ae500d0aab154a32bf963c4242"
PLAN = "6f52089b6e32f8a074ca6e09da2d0e66955cd0e0242414435fb76560e5371b26"
SELECTION = "8740c94c8a2043354ffb1ae5e6ad0df852802815ae17e460deb94d748d3626cf"
SOURCE = "3c4a7dc47c2db86af20da01a0c94a4a9adc5e822dfe0d9ebe8b6f139ac7ea7e7"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, "Exact saved input changed")
    def unique(rows):
        keys = dict(rows)
        require(len(rows) == len(keys), "Duplicate JSON key")
        return keys
    def nonfinite(value):
        raise ValueError("Nonfinite numeric value")
    return json.loads(raw, object_pairs_hook=unique, parse_float=F, parse_constant=nonfinite)


def identity(row):
    return row["group_key_sha256"], row["model_label"]


def scalar(x, low, high):
    require(type(x) in (int, F) and low <= x <= high, "Expected a bounded numeric value")
    return F(x)


def load_groups(freeze, reference):
    require(freeze["policy"] == "openmeva_roc_prediction_freeze_v1"
            and freeze["plan_sha256"] == PLAN and freeze["input_sha256"] == SELECTION
            and freeze["planned"] == freeze["completed"] == 25
            and reference["policy"] == "openmeva_roc_selected_scores_v1"
            and reference["source_sha256"] == SOURCE
            and reference["prediction_freeze_sha256"] == FREEZE, "Saved reference and prediction bindings differ")
    rows = freeze["cases"]
    refs = {identity(r): r for r in reference["records"]}
    require(len(refs) == len(reference["records"]) == len(rows) == 25
            and refs.keys() == {identity(r) for r in rows}, "Unique matched case inventory differs")
    groups = defaultdict(list)
    for row in rows:
        other = refs[identity(row)]
        require(row["state"] == "completed" and other["state"] == "valid"
                and type(other["scores"]) is list and other["scores"], "Unqualified saved case or reference")
        ratings = [scalar(v, 1, 5) for v in other["scores"]]
        groups[row["group_key_sha256"]].append({
            "ref": sum(ratings, F()) / len(ratings),
            "cwr": None if row["cwr"] is None else scalar(row["cwr"], 0, 100),
            "direct": scalar(row["direct"], 1, 5),
        })
    result = list(groups.values())
    require(len(result) == 5 and {len(g) for g in result} == {5}
            and sorted(sum(r["cwr"] is None for r in g) for g in result) == [0, 0, 0, 1, 1],
            "Expected two missing CWR scores in separate openings")
    return result


def sign(a, b):
    return (a > b) - (a < b)


def credit(predicted, ref_direction):
    return F(1, 2) if not predicted else F(predicted == ref_direction)


def paired_credit(scores, pairs):
    return sum((credit(sign(scores[i], scores[j]), ref) for i, j, ref in pairs), F())


def opening(rows):
    pairs = [(i,j,d) for i,j in combinations(range(5), 2) if (d := sign(rows[i]["ref"], rows[j]["ref"]))]
    cwr = [r["cwr"] for r in rows]
    direct = [r["direct"] for r in rows]
    common = [p for p in pairs if cwr[p[0]] is not None and cwr[p[1]] is not None]
    n = len(pairs)
    base = paired_credit(cwr, common)
    direct_all = paired_credit(direct, pairs)
    observed_direct = paired_credit(direct, common)
    if None in cwr:
        position = cwr.index(None)
        cuts = sorted({F(0), F(100)} | {v for v in cwr if v is not None})
        representatives = cuts + [(a+b)/2 for a,b in zip(cuts, cuts[1:])]
        possible = []
        for value in representatives:
            cwr[position] = value
            possible.append(paired_credit(cwr, pairs))
        lo, hi = min(possible), max(possible)
    else:
        lo = hi = base
    return {"strict": n, "common": len(common), "known_cwr": base, "direct_all": direct_all,
            "direct_common": observed_direct, "min_cwr": lo, "max_cwr": hi}


def pick(x, decimals=8):
    return {"exact": str(x), "decimal": round(float(x), decimals)}


def summarize(groups):
    parts = [opening(rows) for rows in groups]
    geometry = sorted((p["strict"], p["strict"]-p["common"]) for p in parts)
    require(geometry == [(9, 0), (9, 0), (9, 0), (9, 4), (10, 4)],
            "Strict pair geometry differs from the retained 46-pair witness")

    def average(key, denominator, equal):
        if equal:
            return sum((p[key] / p[denominator] for p in parts), F()) / len(parts)
        return sum((p[key] for p in parts), F()) / sum(p[denominator] for p in parts)

    report = {}
    for name, eq in (("equal_opening", True), ("pooled_pairs", False)):
        lo, hi, d = (average(k, "strict", eq) for k in ("min_cwr", "max_cwr", "direct_all"))
        cwr_obs, d_obs = (average(k, "common", eq) for k in ("known_cwr", "direct_common"))
        naive = [average("known_cwr", "strict", eq), average("known_cwr", "strict", eq)
                 + average_weight_excluded(parts, eq)]
        report[name] = {
            "observed_common_38_pairs": {"cwr": pick(cwr_obs), "direct": pick(d_obs), "cwr_minus_direct": pick(cwr_obs-d_obs)},
            "matched_all_46_strict_pairs": {"direct": pick(d), "cwr_range": [pick(lo),pick(hi)],
                "cwr_minus_direct_range": [pick(lo-d),pick(hi-d)],
                "incoherent_pair_independent_delta_bounds_for_comparison_only": [pick(x-d) for x in naive]}
        }
    names = Counter(p["strict"] for p in parts)
    return {"policy": "openmeva_cwr_score_completion_sensitivity_v1",
            "prediction_freeze_sha256": FREEZE, "selected_reference_projection_sha256": REFERENCE,
            "plan_sha256": PLAN, "stories": 25, "opening_groups": 5,
            "planned_pairs": 50, "strict_reference_pairs": 46, "reference_ties": 4,
            "strict_pairs_per_opening_distribution": {str(k): v for k, v in sorted(names.items())},
            "strict_pairs_with_missing_cwr": 8, "missing_cwr_cases": 2,
            "strict_pairs_with_known_cwr_direct": 38, "given_hypothetical_score_range": [0,100],
            "comparison": report, "limitations": [
                "Finite retrospective bounds conditional on these fixed story pairs, saved scores and reference means.",
                "Missing CWR scores remain unavailable; hypothetical ranks do not satisfy scorer or admission rules by construction.",
                "No population inference, confidence interval, provider proof, independent human validation or candidate promotion.",
                "Pairs share stories; reader overlap and original display remain unknown.",
            ]}


def average_weight_excluded(parts, equal):
    if equal:
        return sum((F(p["strict"]-p["common"], p["strict"]) for p in parts), F()) / len(parts)
    return F(sum(p["strict"]-p["common"] for p in parts), sum(p["strict"] for p in parts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--reference-projection", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = summarize(load_groups(read(args.freeze, FREEZE), read(args.reference_projection, REFERENCE)))
    result["analyzer_sha256"] = sha256(Path(__file__).read_bytes()).hexdigest()
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as stream:
        stream.write(raw)
    print(sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
