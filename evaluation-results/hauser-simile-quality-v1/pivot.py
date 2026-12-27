"""Reaggregate pinned word-level predictions; never emit texts or row scores."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

from analyze import partition, scores
from fit import PIN

METHODS = ("pivot", "fit", "mean_min", "max_mean", "surprise", "peak_surprise",
           "added", "quality", "BERTS_large", "jaccard")


def compare(groups, values, accept, column=0):
    grid, transitions = [], Counter()
    counts = Counter()
    for group in groups:
        rows = []
        for i,j in combinations(group,2):
            if i not in values or j not in values:
                continue
            a,x = values[i]
            b,y = values[j]
            if not accept(a["added"],b["added"]):
                continue
            if x[column]==y[column]:
                counts["human_ties"] += 1
                continue
            row = []
            for k in METHODS:
                d = (a[k]-b[k])*(x[column]-y[column])
                row.append(1 if d>0 else 0 if d<0 else .5)
            labels = {0:"wrong", .5:"tie", 1:"right"}
            transitions[labels[row[1]]+"->"+labels[row[0]]] += 1
            rows.append(row)
        if rows:
            grid.append(np.mean(rows,axis=0))
    n = len(grid)
    out = dict(groups=n, strict=transitions.total(), human_ties=counts["human_ties"],
               transitions=transitions, methods={})
    if not n:
        return out
    weights = np.random.default_rng(5505).multinomial(n,np.full(n,1/n),10000)
    draws = np.vstack((np.mean(grid,axis=0),weights@grid/n))
    def interval(v):
        return [v[0],*np.percentile(v[1:],[2.5,97.5])]
    for k,v in zip(METHODS,draws.T,strict=True):
        out["methods"][k] = dict(credit=interval(v),pivot_minus=interval(draws[:,0]-v))
    return out


def analyze(path,prediction):
    raw = prediction.read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError("Different predictions")
    data = json.loads(raw)
    groups,inventory = partition(path)
    selected = {i for group in groups for i in group}
    if data["inventory"]!=inventory or set(data["rows"])!=set(map(str,selected)):
        raise ValueError("Different development split")
    values = {}
    with path.open(encoding="utf-8-sig",newline="") as f:
        for i,r in enumerate(csv.DictReader(f)):
            if i not in selected or not (rows:=data["rows"][str(i)]):
                continue
            a,y = scores(r)
            alone,source,one,two = np.array(rows).T
            low = source-np.maximum(one,two)
            avg = source-(one+two)/2
            a.update(pivot=max(low),fit=avg.mean(),mean_min=low.mean(),max_mean=max(avg),
                     surprise=-alone.mean(),peak_surprise=-min(alone),added=len(rows))
            values[i] = a,y
    def all_pairs(a,b):
        return True
    main = compare(groups,values,all_pairs)
    slices = dict(multiple=compare(groups,values,lambda a,b:min(a,b)>=2),
                  equal=compare(groups,values,lambda a,b:a==b))
    columns = [compare(groups,values,all_pairs,i) for i in (1,2,3)]
    def wins(r):
        return r["groups"] and all(r["methods"][k]["pivot_minus"][0]>0 for k in ("fit","surprise"))
    passed = (main["groups"]>=15 and main["methods"]["pivot"]["credit"][0]>=.60
              and all(main["methods"][k]["pivot_minus"][0]>=.03 for k in METHODS[1:])
              and all(r["groups"]>=5 and wins(r) for r in slices.values())
              and sum(map(wins,columns))>=2)
    return dict(source=inventory["source"],prediction=PIN,nonempty=len(values),main=main,
                slices=slices,columns=columns,screen=bool(passed))


if __name__=="__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),indent=2,sort_keys=True,allow_nan=False))
