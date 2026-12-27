"""Compare repeated edit choices under changed source patterns."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

from design import CASES,CHOICES,TASKS,canonical,digest,plan

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/"src"))
sys.path.insert(0,str(ROOT/"literary-style-reader-agreement-v1"))
from hbqrs.pairwise_order_v1 import reconcile_repeated_orders
from cadence import choose,METHODS

PLAN = "48645b098df37c257c1c46811a00b5745a87c95c827ad09fc3e31d8f45e46baf"
BITS = (0,1)


def decode(data):
    spec = plan()
    if data["plan"]!=PLAN or digest(canonical(spec))!=PLAN:
        raise ValueError("Wrong plan")
    panel = {}
    for item,job in zip(data["rows"],spec["schedule"],strict=True):
        if item["slot"]!=job["slot"] or item["prompt_sha256"]!=job["prompt_sha256"]:
            raise ValueError("Mismatched schedule")
        scores = item["scores"]
        if set(scores)!={"choice"} or scores["choice"] not in CHOICES:
            raise ValueError("Unsupported response")
        panel[tuple(job["slot"])] = scores["choice"]
    if len(panel)!=96:
        raise ValueError("Incomplete reading")
    return panel


def controls():
    out = {}
    for i,k in enumerate(METHODS[:7]):
        rows = [[int(choose(x,*c["edits"])[i])*(1-2*s) for s,x in enumerate(c["originals"])]
                for c in CASES]
        out[k] = dict(families=sum(r==[1,1] for r in rows),
                      matches=sum(r.count(1) for r in rows),ties=sum(r.count(0) for r in rows))
    return out


def report(panel,arm):
    rows,drift = [],[]
    repeats,swaps,source_changes,display = (Counter() for _ in range(4))
    ends = [Counter(),Counter()]
    for n,c in enumerate(CASES):
        def pick(t,s,y):
            return panel[t,n,s,y,arm]

        def outcome(t,s,y):
            v = pick(t,s,y)
            if v not in ("A","B"):
                return v
            return "match" if (v=="B")==bool(s^y) else "other"

        states = []
        for s in BITS:
            result = reconcile_repeated_orders(pick(0,s,0),pick(0,s,1),
                                               forward_repeat=pick(1,s,0),reverse_repeat=pick(1,s,1))
            states.append(result["status"])
            swaps.update(result["swapped_order"])
            for y in BITS:
                a,b = [outcome(t,s,y) for t in BITS]
                repeats[a+"->"+b] += 1
                if "CANNOT_ASSESS" not in (a,b):
                    values = {"match":1,"other":0,"TIE":.5}
                    drift.append(abs(values[a]-values[b]))
                for t in BITS:
                    display[pick(t,s,y)] += 1
                    ends[t][outcome(t,s,y)] += 1
        for t,y in product(BITS,BITS):
            a,b = [outcome(t,s,y) for s in BITS]
            source_changes[a+"->"+b] += 1
        rows.append(dict(family=n,form=c["form"],statuses=states,
                         follows=states==["ORIGINAL_A","ORIGINAL_B"],
                         fixed=states[0]==states[1] and states[0] in ("ORIGINAL_A","ORIGINAL_B")))
    return dict(rows=rows,display=display,ends=ends,repeat=repeats,swaps=swaps,
                source_changes=source_changes,matched=len(drift),
                drift=sum(drift)/len(drift) if drift else None,
                follows=sum(r["follows"] for r in rows),fixed=sum(r["fixed"] for r in rows))


def analyze(data):
    panel = decode(data)
    out = {k:report(panel,k) for k in TASKS}
    a,b = out["voice"],out["overall"]
    gains = [x["follows"]-y["follows"] for x,y in zip(a["rows"],b["rows"],strict=True)]
    leave = [(sum(gains)-v)/5 for v in gains]
    base = controls()
    passed = (a["follows"]>=5 and a["follows"]>base["trigram"]["families"]
              and a["follows"]>b["follows"] and min(leave)>0)
    return dict(**out,controls=base,gap=sum(gains)/6,omit_one=[min(leave),max(leave)],
                decision="advance for testing" if passed else "do not advance")


if __name__=="__main__":
    result = controls() if sys.argv[1:]==["--controls"] else analyze(json.loads(Path(sys.argv[1]).read_bytes()))
    print(json.dumps(result,indent=2,sort_keys=True,allow_nan=False))
