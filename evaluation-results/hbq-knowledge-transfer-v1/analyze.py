"""Evaluate the full synthetic knowledge-transfer projection after receipt replay."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import re
import runpy
import sys

from design import canonical, digest, packets, plan, STATES, TASKS

PLAN = "9871a1095782ed01cd5662c48b949f43c0b1a454e4ce8ba7ee2a5692a67d14dd"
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
        counts["lexical_hits"] += sorted(ids)==target(positions,n,state,swap)
        counts["display_order_correct"] += state==swap
    return counts


def target(positions,n,state,swap):
    return [0,positions[n][1-swap]] if state==2 else positions[n]


def analyze(data):
    panel,positions = decode(data)
    # Reuse the previous transition and discrimination definitions. Convert
    # displayed locators to scene identities before comparing across orders.
    report = runpy.run_path(str(Path(__file__).resolve().parents[1]/
                                "hbq-knowledge-order-v1"/"analyze.py"))["report"]
    scenes = {}
    for slot,(v,ids) in panel.items():
        t,n,state,swap,arm = slot
        a,b = positions[n]
        mapping = {a:b,b:a} if swap else {}
        scenes[slot] = v,tuple(sorted(mapping.get(i,i) for i in ids))
    out = {arm:report(scenes,positions,arm) for arm in TASKS}
    for arm,result in out.items():
        relaxed = 0
        for n in FAMILIES:
            row = result["rows"][3*n+2]
            group = [scenes[t,n,2,s,arm] for t,s in product(BITS,BITS)]
            use = positions[n][1]
            row["evidence"] = all(ids==(0,use) for _,ids in group)
            row["joint"] = row["verdict"] and row["evidence"]
            relaxed += row["verdict"] and all(use in ids for _,ids in group)
        result["missing_relaxed_joint"] = relaxed
        result["totals"][STATES[2]] = {
            k:sum(r[k] for r in result["rows"][2::3]) for k in ("verdict","evidence","joint")}
    a,b = out["linked"],out["general"]
    gaps = [x["joint"]-y["joint"] for x,y in zip(a["rows"],b["rows"],strict=True)]
    leave = [sum(v for i,v in enumerate(gaps) if i//3!=n)/9 for n in FAMILIES]
    passed = (sum(x["joint"] for x in a["rows"])>=10 and sum(gaps)>0 and min(leave)>0
              and a["totals"]["CANNOT_ASSESS"]["joint"]==4
              and all(a["totals"][k]["verdict"]>=b["totals"][k]["verdict"] for k in STATES))
    return dict(**out, controls=controls(), joint_gap=sum(gaps)/12, omit_one=[min(leave),max(leave)],
                decision="advance for testing" if passed else "do not advance")


if __name__=="__main__":
    result = controls() if sys.argv[1:]==["--controls"] else analyze(json.loads(Path(sys.argv[1]).read_bytes()))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
