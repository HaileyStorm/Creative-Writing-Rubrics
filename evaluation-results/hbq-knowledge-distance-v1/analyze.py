"""Evaluate the full synthetic knowledge-distance projection after receipt replay."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import re
import runpy
import sys

from design import canonical, digest, packets, plan, STATES, TASKS

PLAN = "518517a62ba42ebf3bbd2d247babedcf53d739cb581054297d072a5a65541aad"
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
        if any(type(x) is not int or x not in range(1,17) for x in (a,b)) or a==b:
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
    counts["constant_correct"] = counts["texts"]//3
    return counts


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
    metrics = ("verdict","evidence","joint")
    by_story = {}
    for name,start in (("press",0),("tide",6)):
        by_story[name] = {arm:{k:sum(r[k] for r in result["rows"][start:start+6])
                               for k in metrics} for arm,result in out.items()}
    gaps = {}
    for k in metrics:
        d = [(s["linked"][k]-s["general"][k])/6 for s in by_story.values()]
        gaps[k] = dict(point=sum(d)/2,omit_one=[min(d),max(d)])
    a,b = out["linked"],out["general"]
    passed = (gaps["verdict"]["omit_one"][0]>0 and gaps["joint"]["omit_one"][0]>=0
              and sum(x["joint"] for x in a["rows"])>=10
              and all(a["totals"][k]["verdict"]>=b["totals"][k]["verdict"] for k in STATES))
    return dict(**out,controls=controls(),by_story=by_story,gaps=gaps,
                decision="advance for testing" if passed else "do not advance")


if __name__=="__main__":
    result = controls() if sys.argv[1:]==["--controls"] else analyze(json.loads(Path(sys.argv[1]).read_bytes()))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
