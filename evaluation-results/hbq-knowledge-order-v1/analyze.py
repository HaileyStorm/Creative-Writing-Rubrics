"""Evaluate the full synthetic knowledge-order projection after receipt replay."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import re
import sys

from design import canonical, digest, packets, plan, STATES, TASKS

PLAN = "508d6aa1b9eec4ec334716eb5599e3a15f2a005a3a25ad74db3c7e6ce0ba34ed"
BITS = (0,1)
FAMILIES = range(4)
CONDITIONS = range(3)


def decode(data):
    spec = plan()
    if data["plan"]!=PLAN or digest(canonical(spec))!=PLAN:
        raise ValueError("Study differs")
    panel = {}
    for row,job in zip(data["rows"],spec["schedule"],strict=True):
        if row["slot"]!=job["slot"] or row["prompt_sha256"]!=job["prompt_sha256"]:
            raise ValueError("Different schedule")
        s = row["scores"]
        if set(s)!={"first","second","verdict"} or s["verdict"] not in STATES:
            raise ValueError("Invalid response")
        a,b = s["first"],s["second"]
        if any(type(x) is not int or x not in range(7) for x in (a,b)) or a==b!=0:
            raise ValueError("Invalid citation")
        panel[tuple(job["slot"])] = s["verdict"],tuple(sorted((a,b)))
    if len(panel)!=96:
        raise ValueError("Incomplete panel")
    return panel,spec["positions"]


def controls():
    positions = plan()["positions"]
    counts = Counter()
    for row,_,text in packets():
        t,n,state,swap,arm = row["slot"]
        if t or arm!="general":
            continue
        words = [re.findall(r"\w+",line.casefold()) for line in text.splitlines()]
        ids = [next((j for j,w in enumerate(words,1) if key in w),0) for key in ("first","knew")]
        counts["texts"] += 1
        counts["lexical_hits"] += sorted(ids)==positions[n]
        counts["display_order_correct"] += state==swap
    return counts


def compare(x,y):
    return x[0]+"->"+y[0], "same" if x[1]==y[1] else "changed"


def report(panel,positions,arm):
    def get(t,n,state,swap):
        return panel[t,n,state,swap,arm]

    rows = []
    states, changes, ranks = Counter(), Counter(), Counter()
    for n,state in product(FAMILIES,CONDITIONS):
        group = [get(t,n,state,s) for t,s in product(BITS,BITS)]
        verdict = all(v==STATES[state] for v,_ in group)
        evidence = all(list(ids)==positions[n] for _,ids in group)
        rows.append(dict(family=n, expected=STATES[state], verdict=verdict, evidence=evidence,
                         joint=verdict and evidence))
        for v,ids in group:
            states[STATES[state]+"->"+v] += 1
            changes["empty_slots"] += ids.count(0)
        for j in BITS:
            for name,(a,b) in (("repeat",(get(0,n,state,j),get(1,n,state,j))),
                               ("swap",(get(j,n,state,0),get(j,n,state,1)))):
                transition, support = compare(a,b)
                changes[name+"_"+transition] += 1
                changes[name+"_support_"+support] += 1

    numeric = {"YES":1,"NO":0}
    for n,s in product(FAMILIES,BITS):
        pair = []
        for t in BITS:
            a,b = [numeric.get(get(t,n,k,s)[0]) for k in BITS]
            pair.append("missing" if None in (a,b) else "intended" if a>b else
                        "opposite" if b>a else "tie")
        ranks["->".join(pair)] += 1
    drift = []
    endpoints = []
    for t in BITS:
        counts = Counter(get(t,n,k,s)[0] for n,k,s in product(FAMILIES,BITS,BITS))
        endpoints.append(dict(floor=counts["NO"], ceiling=counts["YES"],
                              missing=counts["CANNOT_ASSESS"]))
    for n,k,s in product(FAMILIES,BITS,BITS):
        a,b = [numeric.get(get(t,n,k,s)[0]) for t in BITS]
        if None not in (a,b):
            drift.append(abs(a-b))
    totals = {s:{k:sum(r[k] for r in rows if r["expected"]==s)
                 for k in ("verdict","evidence","joint")} for s in STATES}
    return dict(rows=rows, totals=totals, states=states, changes=changes,
                rank_transitions=ranks, endpoints=endpoints, matched=len(drift),
                mean_drift=sum(drift)/len(drift) if drift else None)


def analyze(data):
    panel,positions = decode(data)
    out = {arm:report(panel,positions,arm) for arm in TASKS}
    a,b = out["linked"],out["general"]
    gaps = [x["joint"]-y["joint"] for x,y in zip(a["rows"],b["rows"],strict=True)]
    leave = [sum(v for i,v in enumerate(gaps) if i//3!=n)/9 for n in FAMILIES]
    passed = (sum(x["joint"] for x in a["rows"])>=10 and sum(gaps)>0
              and a["totals"]["CANNOT_ASSESS"]["joint"]==4
              and all(a["totals"][k]["verdict"]>=b["totals"][k]["verdict"] for k in STATES))
    return dict(**out, controls=controls(), joint_gap=sum(gaps)/12, omit_one=[min(leave),max(leave)],
                decision="advance for testing" if passed else "do not advance")


if __name__=="__main__":
    result = controls() if sys.argv[1:]==["--controls"] else analyze(json.loads(Path(sys.argv[1]).read_bytes()))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
