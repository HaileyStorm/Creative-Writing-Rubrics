"""Measure exact score-choice sensitivity on an unchanged OpenMEVA pair universe."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

FREEZE = "a48b193c5c9d83e8700c515f300c99ad9254d6115f2775c6b901010afe8235d4"
REFERENCE = "1429c8a56bc640167e6ba91d2b2f60fc004c05ae500d0aab154a32bf963c4242"
PLAN = "6f52089b6e32f8a074ca6e09da2d0e66955cd0e0242414435fb76560e5371b26"
SELECTION = "8740c94c8a2043354ffb1ae5e6ad0df852802815ae17e460deb94d748d3626cf"
SOURCE = "3c4a7dc47c2db86af20da01a0c94a4a9adc5e822dfe0d9ebe8b6f139ac7ea7e7"
METHODS = ("cwr", "direct")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, "Saved input bytes differ")
    def unique(items):
        obj = dict(items)
        require(len(items) == len(obj), "Duplicate saved key")
        return obj
    def nonfinite(_):
        raise ValueError("Nonfinite saved value")
    return json.loads(raw, object_pairs_hook=unique, parse_float=F, parse_constant=nonfinite)


def identity(r):
    return (r["group_key_sha256"], r["model_label"])


def scalar(value, low, high):
    require(type(value) in (int, F) and low <= value <= high, "Saved score scale differs")
    return F(value)


def matched(freeze, ref):
    require(freeze["policy"] == "openmeva_roc_prediction_freeze_v1"
            and freeze["plan_sha256"] == PLAN and freeze["input_sha256"] == SELECTION
            and freeze["completed"] == freeze["planned"] == 25
            and ref["policy"] == "openmeva_roc_selected_scores_v1"
            and ref["prediction_freeze_sha256"] == FREEZE and ref["source_sha256"] == SOURCE,
            "Plan, prediction or reference binding differs")
    refs = {identity(r):r for r in ref["records"]}
    require(len(refs) == len(ref["records"]) == len(freeze["cases"]) == 25
            and {identity(r) for r in freeze["cases"]} == refs.keys(), "Selected case membership differs")
    groups = defaultdict(list)
    for c in freeze["cases"]:
        r = refs[identity(c)]
        require(c["state"] == "completed" and r["state"] == "valid" and len(r["scores"]) == 5,
                "Expected five previously opened valid rating entries per story")
        groups[c["group_key_sha256"]].append(
            (None if c["cwr"] is None else scalar(c["cwr"], 0, 100), scalar(c["direct"], 1, 5),
             tuple(scalar(x, 1, 5) for x in r["scores"])))
    require(len(groups) == 5 and {len(g) for g in groups.values()} == {5}
            and sorted(sum(r[0] is None for r in g) for g in groups.values()) == [0, 0, 0, 1, 1],
            "Opening or prediction availability geometry differs")
    return list(groups.values())


def sign(l, r):
    return (l > r) - (l < r)


def credit2(pred, truth):
    return 1 if not pred or not truth else 2 if pred == truth else 0


def opening(rows):
    draws = [r[2] for r in rows]
    means = [sum(v,F())/len(v) for v in draws]
    pairs = [(i,j) for i,j in combinations(range(len(rows)), 2)
             if None not in (*rows[i][:2], *rows[j][:2])]
    counts = Counter()
    mean_no_ties, mean_with_ties = [0,0], [0,0]
    plans = []
    for i,j in pairs:
        pred = [sign(rows[i][m], rows[j][m]) for m in range(2)]
        mean = sign(means[i],means[j])
        outcomes = {sign(a,b) for a,b in product(draws[i],draws[j])}
        if mean:
            counts["mean_strict"] += 1
            counts["strict_mean_direction_always_kept"] += outcomes == {mean}
            counts["strict_mean_direction_can_reverse"] += -mean in outcomes
            counts["strict_mean_direction_can_tie"] += 0 in outcomes
            counts["strict_mean_direction_can_reverse_and_tie"] += {-mean,0} <= outcomes
        else:
            counts["mean_ties"] += 1
            counts["mean_tie_can_become_strict"] += outcomes != {0}
            counts["mean_tie_can_go_either_direction"] += {-1,1} <= outcomes
        for m,d in enumerate(pred):
            c = credit2(d,mean)
            mean_with_ties[m] += c
            if mean:
                mean_no_ties[m] += c
        plans.append((i,j,[tuple(credit2(d,t) for d in pred) for t in (-1,0,1)]))

    # Each entry assignment is coherent across all pairs sharing a story.
    # Repeated entries are kept; they create repeated assignments, not
    # additional distinct ranks or independently authenticated assessors.
    range_ = None
    for choices in product(*draws):
        delta = 0
        for i,j,values in plans:
            cwr,direct = values[sign(choices[i],choices[j])+1]
            delta += cwr-direct
        if range_ is None:
            range_ = [delta,delta]
        else:
            range_[0] = min(delta,range_[0])
            range_[1] = max(delta,range_[1])
    return {"eligible":len(pairs), "counts":counts, "mean_strict":mean_no_ties,
            "mean_fixed":mean_with_ties, "delta_extrema":range_}


def metric(n):
    return {"exact":str(n),"decimal":round(float(n),8)}


def summarize(groups):
    per = [opening(g) for g in groups]
    eligible = sum(x["eligible"] for x in per)
    counts = sum((g["counts"] for g in per), Counter())
    require(eligible == 42 and counts["mean_strict"] == 38 and counts["mean_ties"] == 4
            and sorted(g["eligible"] for g in per) == [6,6,10,10,10], "Fixed pair universe differs")

    def aggregate(f, denominator, equal):
        if equal:
            return sum(F(f(r), 2*denominator(r)) for r in per)/len(per)
        return F(sum(f(r) for r in per),2*sum(denominator(r) for r in per))
    result = {}
    for label,equal in (("equal_opening",True),("pooled_pairs",False)):
        group = {}
        for source,denom in (("mean_strict", lambda r:r["counts"]["mean_strict"]),
                            ("mean_fixed", lambda r:r["eligible"])):
            cwr,direct = (aggregate(lambda r:r[source][i],denom,equal) for i in (0,1))
            group[source] = {"cwr":metric(cwr),"direct":metric(direct),"cwr_minus_direct":metric(cwr-direct)}
        group["coherent_cwr_minus_direct_extrema_fixed_42_pairs"] = [
            metric(aggregate(lambda r:r["delta_extrema"][i], lambda r:r["eligible"], equal)) for i in (0,1)]
        result[label] = group
    flags = ("strict_mean_direction_always_kept","strict_mean_direction_can_reverse",
             "strict_mean_direction_can_tie","strict_mean_direction_can_reverse_and_tie",
             "mean_tie_can_become_strict","mean_tie_can_go_either_direction")
    require(counts[flags[0]] + counts[flags[1]] + counts[flags[2]] - counts[flags[3]] == counts["mean_strict"],
            "Direction sensitivity categories disagree")
    return {"policy":"openmeva_coherent_reference_choice_v1", "prediction_freeze_sha256":FREEZE,
            "selected_reference_projection_sha256":REFERENCE, "plan_sha256":PLAN,
            "openings":5,"planned_stories":25,"opened_rating_entries_per_story":5,
            "assignments_per_opening":5**5,
            "planned_pairs":50,"prediction_unavailable_pairs":8,"fixed_prediction_present_pairs":42,
            "strict_mean_pairs":38,"fixed_mean_tied_pairs":4,
            "fixed_pairs_per_opening_distribution":{"6":2,"10":3},
            "reference_direction_sensitivity":{k:counts[k] for k in flags},
            "comparison":result,
            "limitations":["Retrospective finite stress conditional on saved predictions and five entries per story.",
                           "The entries do not identify assessors, report a sampled panel or prove rater independence.",
                           "A reference tie gives both methods half credit; a prediction tie gives that method half credit.",
                           "Neither a confidence interval, missing-score imputation nor population inference."]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--freeze", type=Path, required=True)
    p.add_argument("--reference-projection", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    out = summarize(matched(read(a.freeze,FREEZE),read(a.reference_projection,REFERENCE)))
    out["analyzer_sha256"] = sha256(Path(__file__).read_bytes()).hexdigest()
    raw = (json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with a.output.open("xb") as file:
        file.write(raw)
    print(sha256(raw).hexdigest())


if __name__=="__main__":
    main()
