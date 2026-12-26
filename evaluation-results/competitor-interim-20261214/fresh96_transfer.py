"""Transfer rating levels between two exposed HANNA panels; no model calls."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import mean
import sys

import numpy as np

from fresh96_rank import ARMS, DIMS, check, decode, read

ARCHIVE = "e464ecd5748164ab96a7ba88ae03e0a777edd945ab5fbaee42c38d5ccaae4ec5"
JUDGES = ("sol","grok")
NAMES = ("baseline","child20")


def human(row):
    values = [F(str(row[d])).limit_denominator(3) for d in DIMS]
    check(all(float(x)==row[d] for x,d in zip(values,DIMS)))
    return values


def inputs(schedule, sol, grok, archive):
    raw = archive.read_bytes()
    check(sha256(raw).hexdigest()==ARCHIVE)
    old = list(map(json.loads, raw.splitlines()))
    previous = defaultdict(list)
    for r in old:
        if r["source_model"]!="Human":
            previous[r["prompt_sha256"]].append(human(r["human_means"]))
    check(len(old)==88 and len(previous)==39 and sum(map(len,previous.values()))==80)
    prior = [mean(mean(r[d] for r in g) for g in previous.values()) for d in range(6)]
    plan = {r["cell_id"]:r for r in read(schedule,"schedule")}
    texts, targets, groups = {}, {}, defaultdict(set)
    for r in plan.values():
        i = r["item_id"]
        body = json.loads(decode(r,"payload"))["writing"]
        hashes = tuple(sha256(body[k].encode()).hexdigest() for k in ("prompt","story"))
        check(texts.setdefault(i,hashes)==hashes and r["prompt_group_id"]=="prompt-"+hashes[0][:16])
        check(targets.setdefault(i,human(r["target"]))==human(r["target"]))
        groups[hashes[0]].add(i)
    for n,key in enumerate(("prompt_sha256","story_sha256")):
        new = {h[n] for h in texts.values()}
        check(len(new)==(16,32)[n] and new.isdisjoint(r[key] for r in old))
    check(len(plan)==64 and len(texts)==32 and all(len(g)==2 for g in groups.values()))
    predictions, missing = {}, set()
    for j,path in zip(JUDGES,(sol,grok)):
        for cell in read(path,j):
            row = plan[cell["source_cell_id" if j=="sol" else "cell_id"]]
            check(decode(cell,"payload")==decode(row,"payload"))
            answer = (json.loads(decode(cell,"final_response")) if j=="sol"
                      else json.loads(decode(cell,"native_response"))["structuredOutput"])
            key = j,NAMES[ARMS.index(row["candidate_id"])],row["item_id"]
            check(key not in predictions)
            predictions[key] = [F(str(answer["scores"][d])) for d in DIMS]
            if not all(answer["coverage"][d] for d in DIMS):
                missing.add(row["item_id"])
    check(len(predictions)==128 and len(missing)==1)
    return [sorted(g) for g in groups.values()], targets, predictions, prior, missing

def measure(groups, targets, predictions, prior):
    n = len(groups)
    rng = Random(20261223)
    ix = np.array([rng.choices(range(n), k=n) for _ in range(4000)])

    def stats(values, weights=None):
        x = np.array(values, dtype=float)
        w = np.ones(n) if weights is None else np.array(weights)
        draws = np.sort(x[ix].sum(axis=1)/w[ix].sum(axis=1))
        omit = (x.sum()-x)/(w.sum()-w)
        return dict(point=float(x.sum()/w.sum()), ci95=draws[[99,3899]].tolist(),
                    omit=[float(omit.min()),float(omit.max())])

    def orders(pair):
        return [(x>y)-(x<y) for x,y in zip(*pair)]

    def losses(pairs):
        return [mean(abs(x-y) for i,row in zip(g,pair) for x,y in zip(row,targets[i]))
                for g,pair in zip(groups,pairs)]

    ref = [orders([targets[i] for i in g]) for g in groups]
    strict = [sum(map(abs,t)) for t in ref]
    check(all(strict))
    fixed = losses([[[3]*6]*2]*n)
    constant = losses([[prior]*2]*n)
    out = dict(prompts=n, strict=sum(strict), fixed=stats(fixed), prior=stats(constant),
               prior_minus_fixed=stats([x-y for x,y in zip(constant,fixed)]))

    def describe(pairs):
        order = list(map(orders,pairs))
        values = [v for pair in pairs for row in pair for v in row]
        credit = [sum(F(1+a*b,2) for a,b in zip(s,t) if b) for s,t in zip(order,ref)]
        return dict(mae=stats(losses(pairs)), credit=stats(credit,strict),
                    ties=sum(a==0 and b!=0 for s,t in zip(order,ref) for a,b in zip(s,t)),
                    at_one=values.count(1), at_zero=values.count(0), ceiling=values.count(5),
                    below_one=sum(v<1 for v in values))

    for name in NAMES:
        result, by_judge = {}, []
        for judge in JUDGES:
            raw = [[predictions[judge,name,i] for i in g] for g in groups]
            centered, clipped = [], 0
            for pair in raw:
                delta = [(a-b)/2 for a,b in zip(*pair)]
                proposed = [[p+s*x for p,x in zip(prior,delta)] for s in (1,-1)]
                bounded = [[min(5,max(1,x)) for x in row] for row in proposed]
                clipped += sum(x!=y for a,b in zip(proposed,bounded) for x,y in zip(a,b))
                centered.append(bounded)
            swap = [pair[::-1] for pair in centered]
            changed = sum(x!=y for a,b in zip(raw,centered) for x,y in zip(orders(a),orders(b)))
            scores = losses(centered)
            result[judge] = dict(raw=describe(raw), centered=describe(centered), swapped=describe(swap),
                                 clipped=clipped, changed_orders=changed)
            for k, other in (("prior",constant),("raw",losses(raw)),("swapped",losses(swap))):
                result[judge]["minus_"+k] = stats([x-y for x,y in zip(scores,other)])
            by_judge.append((raw,centered))
        for k,(a,b) in zip(("raw","centered"),zip(*by_judge)):
            result[k+"_judge_distance"] = stats([mean(abs(x-y) for u,v in zip(left,right)
                for x,y in zip(u,v)) for left,right in zip(a,b)])
        out[name] = result
    return out

def analyze(*paths):
    groups, targets, predictions, prior, missing = inputs(*paths)
    common = [g for g in groups if missing.isdisjoint(g)]
    check(len(common)==15)
    full, complete = [measure(g, targets, predictions, prior) for g in (groups,common)]
    passed = {m:all(full[m][j]["minus_"+k]["ci95"][1]<0
                    and complete[m][j]["minus_"+k]["point"]<0
                    and not full[m][j]["changed_orders"]
                    for j in JUDGES for k in ("prior","swapped")) for m in NAMES}
    return dict(full=full, complete=complete, passed=passed, seed=20261223, draws=4000)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),indent=2,sort_keys=True,allow_nan=False))
