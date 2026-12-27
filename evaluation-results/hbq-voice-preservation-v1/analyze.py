"""Separate repeatability, intended sensitivity and anchor dependence."""
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import re
import sys

from design import CASES, SCHEMA, STATES, TASKS, canonical, digest, packets, plan

PLAN = "6e022a10d9762f0886c341c05cb448d1b015143cffda64c9ad5a9f0d6a3d39ef"
BITS = (0,1)
FAMILIES = range(6)


def decode(data):
    spec = plan()
    if data["plan"]!=PLAN or digest(canonical(spec))!=PLAN:
        raise ValueError("Design changed")
    panel = {}
    for row,job in zip(data["rows"],spec["schedule"],strict=True):
        if row["slot"]!=job["slot"] or row["prompt_sha256"]!=job["prompt_sha256"]:
            raise ValueError("Different schedule")
        s = row["scores"]
        if set(s)!={"voice","cue"} or any(v not in SCHEMA["properties"][k]["enum"] for k,v in s.items()):
            raise ValueError("Invalid answer")
        panel[tuple(row["slot"])] = s
    if len(panel)!=96:
        raise ValueError("Incomplete schedule")
    return panel


def rank(a,b):
    if None in (a,b):
        return "missing"
    return "right" if a>b else "wrong" if b>a else "tie"


def baselines():
    scores = {}
    for row,_,text in packets():
        t,n,c,r,arm = row["slot"]
        if t or arm!="general":
            continue
        d = json.loads(text)
        a,b = [set(re.findall(r"\w+",d[k].casefold())) for k in ("original","revision")]
        scores[n,c,r] = dict(constant=1,anchor=int(CASES[n]["line"] in d["revision"]),
                             jaccard=Fraction(len(a&b),len(a|b)))
    return {k:[rank(scores[n,0,r][k],scores[n,1,r][k])
               for n,r in product(FAMILIES,BITS)] for k in scores[0,0,0]}


def controls():
    return {k:Counter(v) for k,v in baselines().items()}


def report(panel,arm):
    def get(t,n,c,r):
        return panel[t,n,c,r,arm]

    def voice(t,n,c,r):
        return get(t,n,c,r)["voice"]

    transitions,anchors,ranks,cues = (Counter() for _ in range(4))
    hits,ends = [Counter(),Counter()],[Counter(),Counter()]
    number = {"kept":1,"lost":0,"unclear":None}
    drift,rows = [],[]
    for n in FAMILIES:
        good = True
        for c,r in product(BITS,BITS):
            a,b = [voice(t,n,c,r) for t in BITS]
            transitions[a+"->"+b] += 1
            cues["same" if get(0,n,c,r)["cue"]==get(1,n,c,r)["cue"] else "changed"] += 1
            if "unclear" not in (a,b):
                drift.append(int(a!=b))
            for t,v in enumerate((a,b)):
                ends[t][v] += 1
                hits[t]["missing" if v=="unclear" else "right" if v==STATES[c] else "wrong"] += 1
                good &= v==STATES[c]
        for t,c in product(BITS,BITS):
            anchors[voice(t,n,c,0)+"->"+voice(t,n,c,1)] += 1
        both = []
        for r in BITS:
            pair = [rank(*(number[voice(t,n,c,r)] for c in BITS)) for t in BITS]
            ranks["->".join(pair)] += 1
            both.append(pair==["right","right"])
        rows.append(dict(family=n,form=CASES[n]["form"],right_twice=both,all_correct=good))
    return dict(rows=rows,correct_by_anchor=[sum(row["right_twice"][r] for row in rows) for r in BITS],
                endpoints=ends,decisions=hits,repeat=transitions,anchor=anchors,cue_repeat=cues,
                anchor_changes=sum(n for k,n in anchors.items() if len(set(k.split("->")))>1),
                rank_transitions=ranks,matched=len(drift),drift=sum(drift)/len(drift) if drift else None)


def analyze(data):
    panel = decode(data)
    out = {k:report(panel,k) for k in TASKS}
    overlap = baselines()["jaccard"]
    for result in out.values():
        hits = [v for row in result["rows"] for v in row["right_twice"]]
        result["correct_by_overlap"] = {k:sum(v for x,v in zip(overlap,hits,strict=True) if x==k)
                                        for k in ("right","wrong")}
    a,b = out["contrast"],out["general"]
    diffs = [sum(x["right_twice"])-sum(y["right_twice"]) for x,y in zip(a["rows"],b["rows"],strict=True)]
    leave = [(sum(diffs)-v)/10 for v in diffs]
    passed = (sum(a["correct_by_anchor"])>=10 and min(a["correct_by_anchor"])>=4 and
              min(leave)>0 and a["anchor_changes"]<=b["anchor_changes"])
    return dict(**out,controls=controls(),gap=sum(diffs)/12,omit_one=[min(leave),max(leave)],
                decision="advance for testing" if passed else "do not advance")


if __name__=="__main__":
    out = controls() if sys.argv[1:]==["--controls"] else analyze(json.loads(Path(sys.argv[1]).read_bytes()))
    print(json.dumps(out,sort_keys=True,indent=2,allow_nan=False))
