"""Compare frozen lexical signals with released human feedback ratings."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
import math
from pathlib import Path
import sys

import numpy as np

from design import select, predict, digest

PIN = "a6b74ceeb7555ff4fc339fb1d14d049767f846a214ab909540fe95309ff7ffb0"
AXES = ("specificity","correctness","error-detection")
METHODS = ("anchors","shared","length","trigram","constant")


def label(row, key):
    x = row[key]
    if x is None or math.isnan(x):
        return None
    if not 0 <= x <= 1:
        raise ValueError("Invalid aggregate")
    return x


def order(x,y):
    return None if x is None or y is None else (x>y)-(x<y)


def summarize(data, axis, common):
    grid = defaultdict(list)
    counts = {k:Counter() for k in METHODS}
    for seed, ratings, scores in data:
        h = ratings[axis]
        if not h or (common and not all(ratings.values())):
            continue
        signed = [h*scores[k] for k in METHODS]
        for k,s in zip(METHODS,signed):
            counts[k][s] += 1
        grid[seed].append(signed)
    n = len(grid)
    if not n:
        return dict(seeds=0, strict=0, methods={})
    points = np.array([np.mean(v,axis=0) for v in grid.values()])*.5+.5
    weights = np.random.default_rng(1254).multinomial(n,[1/n]*n,10000)
    draws = np.vstack((points.mean(axis=0), weights @ points/n))
    def ci(x):
        return [float(x[0]), *np.percentile(x[1:], [2.5,97.5]).tolist()] if n>1 else [float(x[0]),None,None]
    methods = {k:dict(counts=[counts[k][v] for v in (1,0,-1)], credit=ci(x),
                      anchors_minus=ci(draws[:,0]-x)) for k,x in zip(METHODS,draws.T)}
    return dict(seeds=n, strict=sum(map(len,grid.values())), methods=methods)


def analyze(root):
    panel = select(root)
    pred = predict(panel)
    if digest(json.dumps(sorted(pred.items()),separators=(",",":")).encode()) != PIN:
        raise ValueError("Changed predictions")
    for v in pred.values():
        if v["trigram"] is not None:
            v["trigram"] = Fraction(*v["trigram"])
    data, rows = [], {}
    for seed,pairs in panel.items():
        for a,b in pairs:
            x,y = (pred[r["example_id"]] for r in (a,b))
            if x["trigram"] is None or y["trigram"] is None:
                continue
            rows.update({r["example_id"]:r for r in (a,b)})
            data.append((seed,{k:order(label(a,k),label(b,k)) for k in AXES},
                         {k:order(x[k],y[k]) for k in METHODS}))
    results = {}
    for axis in AXES:
        values = [label(r,axis) for r in rows.values()]
        results[axis] = dict(endpoints=[values.count(v) for v in (0,1,None)],
            missing=sum(h[axis] is None for _,h,_ in data), tied=sum(h[axis]==0 for _,h,_ in data),
            available=summarize(data,axis,False), common=summarize(data,axis,True))
    tradeoffs = {}
    for axis in AXES[1:]:
        tradeoffs[axis] = Counter("missing" if h[axis] is None else "equal" if not h[axis] else
                                  "higher" if h[axis]==h["specificity"] else "lower"
                                  for _,h,_ in data if h["specificity"])
    s = results["specificity"]["available"]
    passed = (s["seeds"]>=20 and s["methods"]["anchors"]["credit"][0]>=.65
              and all(s["methods"][k]["anchors_minus"][1]>0 for k in ("length","shared","trigram")))
    return dict(pairs=len(data), feedback=len(rows), seeds=len({s for s,_,_ in data}),
                results=results, tradeoffs=tradeoffs, passed=passed,
                trigram_endpoints=[sum(pred[i]["trigram"]==n for i in rows) for n in (0,1)])


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1])),sort_keys=True,indent=2,allow_nan=False))
