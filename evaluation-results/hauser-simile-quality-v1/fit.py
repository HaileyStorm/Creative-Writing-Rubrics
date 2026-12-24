"""Source-fit contrasts on the exposed HAUSER development groups."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

from analyze import partition, scores

PIN = "fda519530a40081cd7362041cb0012f14a7c6e4ba97e667c262a001cd966f5ca"
CONTROLS = ("quality","BERTS_large","words","jaccard","alone")
METHODS = ("fit","first","second","added",*CONTROLS)


def compare(groups, values, column, nonempty):
    counts = {k:Counter() for k in METHODS}
    grid = []
    ties = flips = skipped = 0
    for group in groups:
        points = []
        for i,j in combinations(group,2):
            a,x = values[i]
            b,y = values[j]
            if nonempty and not (a["added"] and b["added"]):
                skipped += 1
                continue
            if x[column] == y[column]:
                ties += 1
                continue
            flips += int((a["first"]-b["first"])*(a["second"]-b["second"]) < 0)
            row = []
            for k in METHODS:
                outcome = (a[k]-b[k])*(x[column]-y[column])
                counts[k]["right" if outcome>0 else "wrong" if outcome<0 else "tie"] += 1
                row.append(1 if outcome>0 else 0 if outcome<0 else .5)
            points.append(row)
        if points:
            grid.append(np.mean(points,axis=0))
    n = len(grid)
    weights = np.random.default_rng(5505).multinomial(n,np.full(n,1/n),10000)
    samples = np.vstack((np.mean(grid,axis=0),weights@grid/n))
    def interval(x):
        return [float(x[0]),*np.percentile(x[1:],[2.5,97.5]).tolist()]
    results = {k:dict(credit=interval(v),fit_minus=interval(samples[:,0]-v),
                      counts=[counts[k][s] for s in ("right","tie","wrong")])
               for k,v in zip(METHODS,samples.T,strict=True)}
    return dict(groups=n, skipped=skipped, ties=ties, strict=counts["fit"].total(),
                context_flips=flips, methods=results)


def analyze(path, prediction):
    raw = prediction.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Unexpected saved predictions")
    data = json.loads(raw)
    groups, inventory = partition(path)
    selected = {i for g in groups for i in g}
    if data["inventory"] != inventory or set(data["rows"]) != set(map(str,selected)):
        raise ValueError("Unmatched split")
    values = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i,r in enumerate(csv.DictReader(f)):
            if i not in selected:
                continue
            a,y = scores(r)
            rows = data["rows"][str(i)]
            alone, source, one, two = np.mean(rows,axis=0).tolist() if rows else [0]*4
            a.update(added=len(rows),alone=alone,first=source-one,second=source-two,
                     fit=source-(one+two)/2)
            values[i] = a,y
    out = {name:compare(groups,values,i,False) for i,name in enumerate(("mean","label1","label2","label3"))}
    out["nonempty"] = compare(groups,values,0,True)
    primary = out["mean"]["methods"]
    screen = (primary["fit"]["credit"][0] >= .60 and
              all(primary[k]["fit_minus"][0] >= .03 and
                  out["nonempty"]["methods"][k]["fit_minus"][0] > 0 for k in CONTROLS))
    return dict(prediction_sha256=PIN, source=inventory["source"], screen=screen, results=out,
                provenance={k:v for k,v in data.items() if k not in ("rows","inventory")})


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),allow_nan=False,indent=2,sort_keys=True))
