"""Compare two disjoint two-grade means, never sharing a grade across sides."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys

from rank_stability import HERE, PROFILE, READER, HBQ, CYCLES, sign, summarize, ranges

BASE = "85a909e82e8c2feec68305adca294d8133fc7844e890876b12e4bd0419f49f1e"
SPLITS = [(i,j) for i,j in combinations(range(10),2) if set(CYCLES[i]).isdisjoint(CYCLES[j])]


def two(items, scores, human, bounds):
    lo,hi = bounds
    means = {k:[(scores[k][i]+scores[k][j])/2 for i,j in CYCLES] for k in items}
    norm = [100*(v-lo)/(hi-lo) for xs in means.values() for v in xs]
    drift = [100*abs(xs[i]-xs[j])/(hi-lo) for xs in means.values() for i,j in SPLITS]
    counts = Counter()
    directions = Counter()
    for a,b in combinations(sorted(items,key=human.get),2):
        if human[a] == human[b]:
            raise ValueError("Expected strict human pairs")
        orders = [sign(y-x) for x,y in zip(means[a],means[b],strict=True)]
        directions.update(orders)
        for i,j in SPLITS:
            x,y = orders[i],orders[j]
            if x == y:
                counts[{1:"correct_both", -1:"wrong_both", 0:"both_tied"}[x]] += 1
            else:
                counts["reversal" if x*y else "one_tied"] += 1
    total = counts.total()
    if len(SPLITS)!=15 or total*2 != 3*directions.total():
        raise ValueError("Split inventory differs")
    stats = {k: counts[k] for k in ("correct_both","wrong_both","both_tied","one_tied","reversal")}
    metrics = dict(strict_stability=(counts["correct_both"]+counts["wrong_both"])/total,
                   reversal=counts["reversal"]/total, correct_both=counts["correct_both"]/total,
                   drift=float(sum(drift,F())/len(drift)),
                   reader_credit=(directions[1]+directions[0]/2)/directions.total())
    return dict(metrics=metrics, comparisons=total, outcomes=stats, mean_scores=len(norm),
                drift_pairs=len(drift), max_drift=float(max(drift)),
                directions=dict(agree=directions[1],reverse=directions[-1],ties=directions[0]),
                floor=norm.count(0),near_floor=sum(n<=10 for n in norm),
                ceiling=norm.count(100),near_ceiling=sum(n>=90 for n in norm))


def delta(left,right):
    return {k:left[k]-right[k] for k in left}


def main(root,contract,output):
    for file,pin in [("analyze.py",READER), ("profile.json",PROFILE), ("rank-stability.json",BASE)]:
        if sha256((HERE/file).read_bytes()).hexdigest()!=pin:
            raise ValueError("Changed input: "+file)
    baseline = json.loads((HERE/"rank-stability.json").read_bytes())
    profile = json.loads((HERE/"profile.json").read_bytes())
    reader = runpy.run_path(str(HERE/"analyze.py"))
    panel,prompts,groups,human,_ = reader["load_inputs"](root.resolve(),contract.resolve(),profile)
    scales = json.loads((HERE.parents[1]/profile["base_profile"]["locator"]).read_bytes())["native_ranges"]
    result = {}
    for cohort, items in groups.items():
        arms = {k:two(items,s,human,scales[k]) for k,s in panel.items()}
        for k,v in arms.items():
            single = baseline["cohorts"][cohort]["arms"][k]["metrics"]
            v["minus_single"] = delta(v["metrics"],single)
            v["minus_two_pass_cwr"] = delta(v["metrics"],arms[HBQ]["metrics"])
            changes = []
            for prompt in sorted({prompts[i] for i in items}):
                kept = [i for i in items if prompts[i]!=prompt]
                args = kept,panel[k],human,scales[k]
                changes.append(delta(two(*args)["metrics"],summarize(*args)["metrics"]))
            v["omit_prompt_range_minus_single"] = ranges(changes)
        result[cohort] = arms
    with output.open("x",encoding="utf8",newline="\n") as out:
        json.dump(dict(cohorts=result,baseline=BASE,script=sha256(Path(__file__).read_bytes()).hexdigest()),
                  out,sort_keys=True,indent=2,allow_nan=False)
        out.write("\n")


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
