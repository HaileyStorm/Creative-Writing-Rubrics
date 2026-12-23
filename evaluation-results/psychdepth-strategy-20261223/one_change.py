"""One binary answer change anywhere in an exposed panel; never modify saved grades."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np
import facets
import analyze as psych

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"hbq-dryad-sol-dev30-development-20261023"))
import analysis as dry
import transfer


def counts(bank):
    result = []
    for module,keys in facets.FACETS.items():
        states = Counter(bank[module+"."+k] for k in keys)
        result.append((states["YES"],states["YES"]+states["NO"]))
    return result


def sweep(banks, baseline, metric, pooled, pairs):
    scores = [F(sum(y for y,n in b),sum(n for y,n in b)) if pooled else
              sum(F(y,n) for y,n in b)/3 for b in banks]
    reference, original = metric(baseline), metric(scores)
    trials, broken, steps = [], set(), []
    for i,b in enumerate(banks):
        for y,n in b:
            step = F(1,sum(total for _,total in b)) if pooled else F(1,3*n)
            for delta,multiplicity in ((-step,y),(step,n-y)):
                if not multiplicity:
                    continue
                changed = scores.copy()
                changed[i] += delta
                result = metric(changed)
                trials.extend([result]*multiplicity)
                steps.append(step)
                if result <= reference:
                    broken.add(i)
    return dict(stories=len(scores),binary_slots=len(trials),full_cwr=float(reference),
                original=float(original),minimum=float(min(trials)),maximum=float(max(trials)),
                maximum_point_change=float(100*max(steps)),
                at_or_below_full=sum(t<=reference for t in trials),stories_at_or_below_full=len(broken),
                floor=scores.count(0),ceiling=scores.count(1),distinct=len(set(scores)),
                tied_pairs=sum(scores[i]==scores[j] for i,j in pairs))


def both(banks, baseline, metric, pairs=None):
    if pairs is None:
        pairs = list(combinations(range(len(banks)),2))
    return {k:sweep(banks,baseline,metric,k=="pooled",pairs) for k in ("balanced","pooled")}


def psychdepth(root):
    psych.read(Path(psych.__file__),facets.LOADER)
    groups = psych.load(root)
    base = root/"psychdepth-practical-20261208"
    inv = json.loads(psych.read(base/"verified-predictions/manifest-known-through-061.json",psych.INVENTORY))
    pins = {r["case"]:r["sha256"] for r in inv["records"]}
    banks, baseline, edges = [], [], []
    for group in groups.values():
        offset = len(banks)
        for item in group:
            case = "case-%03d" % item["case"]
            pred = json.loads(psych.read(base/"verified-predictions"/(case+".json"),pins[item["case"]]))
            score = json.loads(psych.read(base/case/"cwr-run/score.json",pred["cwr_local_replay"]["score_sha256"]))
            banks.append(counts({q["question_id"]:q["verdict"] for d in score["domains"] for q in d["questions"]}))
            baseline.append(item["cwr"])
        for i,j in combinations(range(len(group)),2):
            votes = sum(psych.sign(a,b) for a,b in zip(group[i]["labels"],group[j]["labels"],strict=True))
            edges.append((offset+i,offset+j,F(votes,10*len(groups)*(len(group)*(len(group)-1)//2))))

    def credit(values):
        return F(1,2)+sum(weight*psych.sign(values[i],values[j]) for i,j,weight in edges)

    results = both(banks,baseline,credit,[(i,j) for i,j,_ in edges])
    # Cross the same ten premises and five readers for each projection.
    grid = []
    offset = 0
    for group in groups.values():
        items = []
        for i,x in enumerate(group):
            b = banks[offset+i]
            items.append([F(sum(y for y,n in b),sum(n for _,n in b)),sum(F(y,n) for y,n in b)/3,
                          x["cwr"],x["effect"],x["pds"],x["words"]])
        offset += len(group)
        comparisons = []
        for i,j in combinations(range(len(group)),2):
            signs = np.array([psych.sign(a,b) for a,b in zip(items[i],items[j])])
            readers = np.array([psych.sign(a,b) for a,b in zip(group[i]["labels"],group[j]["labels"])])
            comparisons.append((1+readers[:,None]*signs)/2)
        grid.append(np.mean(comparisons,axis=0))
    rng = np.random.default_rng(20261223)
    p = rng.integers(len(grid),size=(10000,len(grid),1))
    r = rng.integers(5,size=(10000,1,5))
    results["pooled_minus"] = gaps(np.array(grid)[p,r].mean(axis=(1,2)),
                                   ["balanced","cwr","effect","pds","words"])
    return results


def gaps(draws,names):
    return {name:np.quantile(draws[:,0]-draws[:,j],[.025,.975]).tolist()
            for j,name in enumerate(names,1)}


def dryad(replay, root):
    saved = json.loads(transfer.checked(replay,transfer.PINS["replay"]))
    dev = {r["pass_id"]:r for r in saved["endpoint_sol_rows"] if r["partition"]=="DEV"}
    panel = json.loads(transfer.checked(root/"dryad-sol-dev30-328/private-panel.json",transfer.PINS["panel"]))
    banks = []
    for row in panel:
        r = dev[row["pass_id"]]
        if r["original_opaque_story_id"]!=row["opaque_story_id"] or r["score"]!=row["score"]:
            raise ValueError("Story mismatch")
        banks.append(counts({q["question_id"]:q["verdict"] for q in r["canonical_verdicts"]}))
    results = {}
    weights = np.random.default_rng(20261223).multinomial(30,np.full(30,1/30),10000)
    vectors = [transfer.vectors(values,weights) for values in (
        [F(sum(y for y,n in b),sum(n for _,n in b)) for b in banks],
        [sum(F(y,n) for y,n in b)/3 for b in banks],[r["score"] for r in panel])]
    for axis in dry.PRIMARY:
        targets = [dry.fraction(row["axis_means"][axis]) for row in panel]
        results[axis] = both(banks,[r["score"] for r in panel],lambda v:dry.rho(v,targets))
        target = transfer.vectors(targets,weights)
        draws = np.column_stack([(v*target).sum(axis=1) for v in vectors])
        results[axis]["pooled_minus"] = gaps(draws,["balanced","cwr"])
    return results


if __name__=="__main__":
    live,replay,root = map(Path,sys.argv[1:])
    print(json.dumps(dict(psychdepth=psychdepth(live),dryad=dryad(replay,root)),
                     sort_keys=True,indent=2,allow_nan=False))
