"""Development sensitivity to exact citation reuse in the seven-leaf bank."""
from collections import defaultdict, Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from joint_repeat import source, sign
from passages import PIN, index, read

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.repeat_rank_v1 import compare_repeat_methods


def capped(record, weights):
    raw, separate = Counter(), Counter()
    strongest = defaultdict(dict)
    for q,(state,spans) in record.items():
        if state not in ("YES","NO"):
            continue
        w = weights[q]
        raw[state] += w
        hits = {s for s in spans if s[0]==0}
        if not hits:
            separate[state] += w
        for s in hits:
            strongest[state][s] = max(strongest[state].get(s,0), w/len(hits))

    def mass(k):
        return separate[k]+sum(strongest[k].values())

    def score(y,n):
        return round(100*y/(y+n),4)

    return dict(canonical=score(raw["YES"],raw["NO"]), negative=score(raw["YES"],mass("NO")),
                both=score(mass("YES"),mass("NO")))


def inputs(first, repeat):
    rep,plan,old,refs = [source["load"](p,k) for p,k in zip(
        (repeat/"predictions.private.json",repeat/"prepared-v1/plan.json",
         first/"predictions-v1.private.json",first/"references-v1.private.json"),
        ("repeat","plan","first","reference"),strict=True)]
    a,b = index(first,"live-cohesentia-v1"),index(repeat,"live-repeatability-v1")
    digest = sha256()
    records = {k:[read(r,digest,Counter()) for r in (a[k],b[k])] for k in sorted(b)}
    if digest.hexdigest()!=PIN:
        raise ValueError("Verdict bindings changed")
    passes = [defaultdict(dict),defaultdict(dict)]
    truth, strata = {}, defaultdict(list)
    for i,(case,row) in enumerate(zip(plan["cases"],rep["rows"],strict=True)):
        j = case["source_ordinal"]-1
        ref, prior = refs["rows"][j],old["rows"][j]
        k = case["story_sha256"]
        if (row["ordinal"]!=i+1 or case["ordinal"]!=i+1 or k in truth or
                any(not case[s]==ref[s]==prior[s] for s in ("sourceKey","storyID"))):
            raise ValueError("Different story")
        raw = (a[k][2].parent/"score.json").read_bytes()
        if sha256(raw).hexdigest()!=prior["cwr"]["score_sha256"]:
            raise ValueError("Different first score")
        domain, = json.loads(raw)["domains"]
        weights = {q["question_id"]: F(str(q["weight"])) for q in domain["questions"]}
        truth[k] = F(str(ref["holistic"]["consensus"]))
        strata[case["stratum"]].append(i)
        for out,t,record in zip(passes,("first","second"),records[k],strict=True):
            if weights.keys()!=record.keys() or {q:v[0] for q,v in record.items()}!=row[t+"_states"]:
                raise ValueError("Different bank")
            scores = capped(record,weights)
            if scores["canonical"]!=F(str(row[t+"_canonical"])):
                raise ValueError("Canonical reconstruction differs")
            scores.update(direct=F(str(row[t+"_direct"])), projection=100*F(str(row[t+"_projection"])))
            for name,v in scores.items():
                out[name][k] = v
    return passes,truth,strata


def analyze(first,repeat):
    passes,refs,strata = inputs(first,repeat)
    methods = compare_repeat_methods(*passes,refs,score_bounds={k:(0,100) for k in passes[0]})
    reports = {k:v["common"] for k,v in methods["methods"].items()}
    rng = np.random.default_rng(20261223)
    w = np.ones((10001,12),dtype=int)
    for group in ("below_ceiling","ceiling"):
        w[1:,strata[group]] = rng.multinomial(6,[1/6]*6,10000)
    i,j = np.triu_indices(12,1)

    def order(values):
        x = [values[k] for k in refs]
        return np.array([sign(x[a]-x[b]) for a,b in zip(i,j)])

    signed = w[:,i]*w[:,j]*order(refs)
    n = abs(signed).sum(axis=1)
    valid = n>0
    def margin(x):
        return (signed[valid]@x)/n[valid]

    def summary(x):
        return [float(x[0]),*np.percentile(x[1:],[2.5,97.5]).tolist()]

    draws = {}
    for name,row in reports.items():
        a,b = [order(p[name]) for p in passes]
        draws[name] = dict(first_credit=.5+.5*margin(a), repeat_credit=.5+.5*margin(b),
                           net_stable=margin(np.where(a==b,a,0)))
        row["changed_scores"] = [sum(p[name][k]!=p["canonical"][k] for k in refs) for p in passes]
        row["estimates"] = {k:summary(x) for k,x in draws[name].items()}
        if any(abs(row[k]-x[0])>1e-12 for k,x in draws[name].items()):
            raise ValueError("Different point estimate")
    for name in ("negative","both"):
        reports[name]["minus"] = {control:{k:summary(x-draws[control][k]) for k,x in draws[name].items()}
                                  for control in ("canonical","direct","projection")}
    c,m = reports["canonical"],reports["negative"]
    passed = (all(x[0]>=.03 for x in m["minus"]["canonical"].values())
              and m["net_stable"]>=reports["direct"]["net_stable"]
              and m["mean_absolute_drift_pct_points"]<=c["mean_absolute_drift_pct_points"]
              and m["ranks"]["reversed"]<=c["ranks"]["reversed"])
    return dict(methods=reports,passed=passed,undefined=int(sum(~valid)),seed=20261223,draws=10000)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),sort_keys=True,indent=2,allow_nan=False))
