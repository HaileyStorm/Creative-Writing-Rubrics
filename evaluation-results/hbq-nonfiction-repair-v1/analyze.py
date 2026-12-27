"""Analyze a complete public projection, following independent receipt replay."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
from statistics import mean
import sys

from design import canonical, digest, plan, STATES

PLAN = "9839444a93469329af23e0047360d9125e45ad5b7112c619dcd2fe24febc93ae"
BITS = (0,1)
VERSIONS = list(product(BITS, repeat=2))
BINARY = {"YES":1, "NO":0}


def decode(data):
    spec = plan()
    if data["plan"] != PLAN or digest(canonical(spec)) != PLAN:
        raise ValueError("Design differs")
    panel = {}
    for job,row in zip(spec["schedule"],data["rows"],strict=True):
        if job["slot"] != row["slot"] or row["prompt_sha256"] != job["prompt_sha256"]:
            raise ValueError("Prompt differs")
        t,n,x,y,arm = job["slot"]
        s = row["scores"]
        if set(s) != set(spec["schema"][arm]["required"]):
            raise ValueError("Wrong fields")
        for k,v in s.items():
            if k in ("rating","line"):
                if type(v) is not int or not 1 <= v <= (7 if k=="rating" else 3):
                    raise ValueError("Invalid rating or line")
            elif v not in STATES:
                raise ValueError("Invalid verdict")
        panel[n,x,y,t,arm] = s
    if len(panel)!=96:
        raise ValueError("Incomplete study")
    return panel,spec["changing_lines"]


def scores(panel):
    values = {}
    for n,(x,y),t in product(range(4),VERSIONS,BITS):
        key = n,x,y,t
        whole = panel[(*key,"whole")]
        lines = panel[(*key,"lines")]
        vector = [BINARY.get(lines[f"line{i}"]) for i in range(1,4)]
        values[key] = dict(
            whole=BINARY.get(whole["verdict"]), direct=panel[(*key,"direct")]["rating"],
            lines=0 if 0 in vector else None if None in vector else 1,
            fraction=None if None in vector else sum(vector)/3,
            **{f"line{i}":v for i,v in enumerate(vector,1)})
    return values


def endpoints(pairs, low, high):
    drift = [abs(a-b) for a,b in pairs if None not in (a,b)]
    return dict(planned=len(pairs), matched=len(drift),
                changed=sum(x!=0 for x in drift), drift=mean(drift) if drift else None,
                passes=[dict(floor=p.count(low), ceiling=p.count(high), missing=p.count(None))
                        for p in zip(*pairs)])


def direction(before, after):
    if before is None or after is None:
        return None
    return (after>before)-(after<before)


def classify(a,b):
    if a is None or b is None:
        return "missing"
    if a==b:
        return {1:"improved",0:"tied_twice",-1:"worse"}[a]
    return "reversed" if a*b<0 else "tied_once"


def repairs(values, changing, partial):
    orders = {m:[] for m in ("whole","lines","fraction","target","direct")}
    spill = Counter()
    for n,index in product(range(4),BITS):
        bits = [int(partial)]*2
        bits[index] = 1
        before = [values[(n,*bits,t)] for t in BITS]
        bits[index] = 0
        after = [values[(n,*bits,t)] for t in BITS]
        target = "line"+str(changing[n][index])
        for mode,rows in orders.items():
            key = target if mode=="target" else mode
            rows.append([direction(a[key],b[key]) for a,b in zip(before,after)])
        for k in ("line1","line2","line3"):
            if k!=target:
                for a,b in zip(before,after):
                    spill["unchanged" if a[k]==b[k] else "changed"] += 1
    report = {}
    for mode,rows in orders.items():
        credit = []
        for readings in zip(*rows):
            points = [(1+d)/2 for d in readings if d is not None]
            credit.append(dict(n=len(points), credit=mean(points) if points else None))
        report[mode] = dict(transitions=Counter(classify(*r) for r in rows), passes=credit)
    gains = [int(a==[1,1])-int(b==[1,1]) for a,b in zip(orders["fraction"],orders["direct"])]
    omit = [mean(g for j,g in enumerate(gains) if j//2!=i) for i in range(4)]
    return dict(methods=report, other_lines=spill, stable_gap=mean(gains),
                omit_one=[min(omit),max(omit)])


def analyze(data):
    panel, changing = decode(data)
    values = scores(panel)
    exact, pointer = [], []
    complete = {m:[] for m in ("whole","lines","direct")}
    for n,ids in enumerate(changing):
        localized = []
        correct = {m:[] for m in complete}
        for (x,y),t in product(VERSIONS,BITS):
            row = values[n,x,y,t]
            errors = {k for k,b in zip(ids,(x,y)) if b}
            localized.append(all(row[f"line{k}"]==int(k not in errors) for k in range(1,4)))
            for m in complete:
                value = int(row[m]==7) if m=="direct" else row[m]
                correct[m].append(value==int(not errors))
            if len(errors)==1:
                pointer.append(row["whole"]==0 and panel[n,x,y,t,"whole"]["line"] in errors)
        exact.append(all(localized))
        for m in complete:
            complete[m].append(all(correct[m]))
    summary = {}
    for m in (*complete,"fraction","individual"):
        keys = ("line1","line2","line3") if m=="individual" else [m]
        pairs = [[values[n,x,y,t][k] for t in BITS]
                 for n,(x,y),k in product(range(4),VERSIONS,keys)]
        summary[m] = endpoints(pairs,1,7) if m=="direct" else endpoints(pairs,0,1)
    partial = repairs(values,changing,True)
    final = repairs(values,changing,False)
    passed = (sum(exact)>=3 and sum(complete["lines"])==max(map(sum,complete.values()))
              and partial["stable_gap"]>0)
    return dict(exact=exact, complete=complete, summary=summary, partial=partial, final=final,
                pointer_each=[sum(pointer[t::2]) for t in BITS],
                pointer_both=sum(a and b for a,b in zip(pointer[::2],pointer[1::2])),
                decision="advance for testing" if passed else "do not advance")


if __name__=="__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_bytes())), indent=2,
                     sort_keys=True, allow_nan=False))
