"""Finite sensitivity bounds on the opened novel excerpts, not imputed judgments."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import csv
import json
import sys

import recount as r

FREEZE = "b43c765dbe65aeafd1d3d8be3ef917bd0441926943c237c218318106ba62c5ba"


def panel(root):
    plan = (root/"narradetect-frozen-requests-v1/plan.json").read_bytes()
    pred = (root/"narradetect-predictions-freeze-v1.json").read_bytes()
    if r.sha(plan) != r.PLAN_SHA or r.sha(pred) != FREEZE:
        raise ValueError("Changed plan or freeze")
    frozen = json.loads(pred)
    r.validate_freeze(frozen, json.loads(plan))
    rows = frozen["cases"]
    selected = {x["source_id"]: x for x in rows}
    source = root/"NarraDetect_Scalar_AllModels.original.csv"
    if r.sha(source.read_bytes()) != r.SOURCE_SHA:
        raise ValueError("Changed source")
    refs = {}
    with source.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = row["ID"]
            if key not in selected:
                continue
            text = row["TEXT"].encode()
            if (key in refs or row["GENRE"] != selected[key]["genre"] or
                    selected[key]["artifact"] != {"bytes":len(text),"sha256":r.sha(text)}):
                raise ValueError("Changed excerpt")
            refs[key] = {c:{d:r.rating(row[f"{c}_{d}"]) for d in r.DIMENSIONS} for c in r.CODERS}
    prior = json.loads(Path(__file__).with_name("aggregate.json").read_bytes())
    if r.analyze(rows, refs) != prior["dimensions"]:
        raise ValueError("Original comparison differs")
    return rows, refs


def score(values, pairs):
    outcomes = Counter()
    for high, low in pairs:
        x,y = values[high],values[low]
        if x is None or y is None:
            outcomes["missing"] += 1
        else:
            outcomes["right" if x > y else "wrong" if x < y else "tie"] += 1
    return outcomes


def twice(counts):
    return 2*counts["right"] + counts["tie"]


def measure(rows, refs, dim, coders):
    observed = {k:Counter() for k in ("cwr","direct","binary_direct")}
    limits = {k:[0,0] for k in observed}
    total = 0
    for genre in r.GENRES:
        items = [x for x in rows if x["genre"] == genre]
        pairs = []
        for i,j in combinations(range(len(items)),2):
            for c in coders:
                a,b = [refs[items[t]["source_id"]][c][dim] for t in (i,j)]
                if a in (None,3) or b in (None,3) or a == b:
                    continue
                pairs.append((i,j) if a>b else (j,i))
        total += len(pairs)
        direct = [x["direct"][dim] for x in items]
        values = dict(cwr=[{"YES":1,"NO":0,"CANNOT_ASSESS":None}[x["cwr"][dim]] for x in items],
                      direct=[None if v==3 else v for v in direct],
                      binary_direct=[None if v==3 else int(v>3) for v in direct])
        for k,vec in values.items():
            observed[k].update(score(vec,pairs))
            domain = (1,2,4,5) if k=="direct" else (0,1)
            choices = [domain if v is None else (v,) for v in vec]
            points = [twice(score(v,pairs)) for v in product(*choices)]
            limits[k][0] += min(points)
            limits[k][1] += max(points)
    methods = {}
    for k,c in observed.items():
        if sum(c.values()) != total:
            raise ValueError("Unreconciled slots")
        methods[k] = dict(counts=dict(c), bounds=[x/(2*total) for x in limits[k]] if total else None)
    gaps = {}
    if total:
        for k in ("direct","binary_direct"):
            gaps[k] = [(limits[k][j]-limits["cwr"][1-j])/(2*total) for j in (0,1)]
    return dict(strict=total, methods=methods, minus_cwr=gaps)


if __name__ == "__main__":
    rows, refs = panel(Path(sys.argv[1]))
    results = {}
    for d in r.DIMENSIONS:
        result = measure(rows,refs,d,r.CODERS)
        omitted = [measure(rows,refs,d,cs) for cs in combinations(r.CODERS,2)]
        result["omit_coder_envelope"] = {
            k:[min(v["minus_cwr"][k][0] for v in omitted if v["strict"]),
               max(v["minus_cwr"][k][1] for v in omitted if v["strict"])]
            for k in result["minus_cwr"]}
        result["undefined_omissions"] = sum(not v["strict"] for v in omitted)
        results[d] = result
    print(json.dumps(dict(dimensions=results, freeze=FREEZE, source=r.SOURCE_SHA),
                     sort_keys=True,indent=2,allow_nan=False))
