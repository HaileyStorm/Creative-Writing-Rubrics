"""Matched ranking stability from five retained HANNA gradings per method."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
READER = "4c4aab65fc660862597efda95d518f48710e613c7b9f80e29b48ad49feb05fb5"
PROFILE = "d1e9d5cc3432f5edaeba63f2c4d74fba0dac87364f26ad8f3f1bc08f123c8767"
HBQ = "hbq_short_story_batch32"
CYCLES = list(combinations(range(5), 2))


def sign(x):
    return int(x > 0) - int(x < 0)


def transition(x,y):
    if x == y:
        return "both_tied" if x == 0 else "same_strict"
    return "tied_to_strict" if x == 0 else "strict_to_tied" if y == 0 else "reversed"


def summarize(items, scores, human, bounds, *, crossed=False):
    lo,hi = bounds
    scaled = [100*(v-lo)/(hi-lo) for item in items for v in scores[item]]
    drift = [100*abs(scores[item][i]-scores[item][j])/(hi-lo) for item in items for i,j in CYCLES]
    outcomes, aligned = Counter(), Counter()
    stable_correct = strict_human = 0
    for a,b in combinations(sorted(items),2):
        truth = sign(human[a]-human[b])
        orders = [sign(x-y) for x,y in zip(scores[a],scores[b],strict=True)]
        if truth:
            aligned.update(truth*x for x in orders)
        if crossed:
            pairs = ((sign(scores[a][i]-scores[b][k]),sign(scores[a][j]-scores[b][l]))
                     for (i,j),(k,l) in product(permutations(range(5),2),repeat=2))
        else:
            pairs = ((orders[i],orders[j]) for i,j in CYCLES)
        for x,y in pairs:
            outcomes[transition(x,y)] += 1
            if truth:
                strict_human += 1
                stable_correct += x == y == truth
    total = sum(outcomes.values())
    if total != len(items)*(len(items)-1)//2*(400 if crossed else 10):
        raise ValueError("Incomplete comparisons")
    order = {k:outcomes[k] for k in ("same_strict","both_tied","strict_to_tied","tied_to_strict","reversed")}
    metrics = dict(strict_stability=order["same_strict"]/total, reversal=order["reversed"]/total,
                   correct_both=stable_correct/strict_human if strict_human else None)
    if crossed:
        return dict(orders=order, metrics=metrics)
    metrics.update(drift=float(sum(drift,F())/len(drift)),
                   reader_credit=(aligned[1]+aligned[0]/2)/sum(aligned.values()) if aligned else None)
    return dict(orders=order, metrics=metrics, scores=len(scaled), distinct=len(set(scaled)),
                exact_floor=scaled.count(0), near_floor=sum(v<=10 for v in scaled),
                exact_ceiling=scaled.count(100), near_ceiling=sum(v>=90 for v in scaled),
                max_drift=float(max(drift)), drift_pairs=len(drift),
                strict_reader_pairs=sum(aligned.values())//5, correct_both=stable_correct,
                reader_directions=dict(agree=aligned[1],tie=aligned[0],reverse=aligned[-1]))


def ranges(rows):
    return {k:[min(v),max(v)] if (v:=[r[k] for r in rows if r[k] is not None]) else None
            for k in rows[0]}


def main(source, contract, destination):
    if sha256((HERE/"analyze.py").read_bytes()).hexdigest()!=READER:
        raise ValueError("Source reader differs")
    api = runpy.run_path(str(HERE/"analyze.py"))
    raw = (HERE/"profile.json").read_bytes()
    if sha256(raw).hexdigest()!=PROFILE:
        raise ValueError("Source profile differs")
    profile = json.loads(raw)
    panel,prompts,cohorts,human,_ = api["load_inputs"](source.resolve(),contract.resolve(),profile)
    bounds = json.loads((HERE.parents[1]/profile["base_profile"]["locator"]).read_bytes())["native_ranges"]
    report = {}
    for cohort,items in cohorts.items():
        groups = sorted({prompts[i] for i in items})
        arms = {k:summarize(items,s,human,bounds[k]) for k,s in panel.items()}
        omitted = [{k:summarize([i for i in items if prompts[i]!=g],s,human,bounds[k])["metrics"]
                    for k,s in panel.items()} for g in groups]
        for k,row in arms.items():
            row["crossed"] = summarize(items,panel[k],human,bounds[k],crossed=True)
            row["omit_prompt_range"] = ranges([r[k] for r in omitted])
            def difference(a,b):
                return {m:a[m]-b[m] if a[m] is not None and b[m] is not None else None for m in a}
            row["minus_cwr"] = difference(row["metrics"],arms[HBQ]["metrics"])
            row["omit_prompt_range_minus_cwr"] = ranges([difference(r[k],r[HBQ]) for r in omitted])
        report[cohort] = dict(stories=len(items),prompt_groups=len(groups),arms=arms)
    result = dict(cohorts=report,reader=READER,profile=PROFILE,script=sha256(Path(__file__).read_bytes()).hexdigest())
    with destination.open("x",encoding="utf8",newline="\n") as out:
        json.dump(result,out,indent=2,sort_keys=True,allow_nan=False)
        out.write("\n")


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
