"""Pinned expert and novice beauty comparison; development items only."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys

import numpy as np

from layout import design, FEATURES

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"hbq-graded-imagery-41-20261223"))
from haiku_headers import analyze as headers

SCRIPT = "cc5a3d497c152c07efb258d4d9d6e5710c2667ee92022ee5a994ff17bb4c9c12"


def collect(rows,script,exports):
    items = sum(design(rows)["development"],[])
    headers(exports)
    if sha256(script).hexdigest()!=SCRIPT:
        raise ValueError("Different analysis script")
    lines = script.decode("utf-8-sig").splitlines()
    excluded, = re.findall(r'id != "([^"]+)"',lines[45])
    codes = [{k:int(v) for k,v in re.findall(r'"([^"]+)" = ([1-7])',lines[i])} for i in (56,78)]
    if codes[0]!=codes[1] or sorted(codes[0].values())!=list(range(1,8)):
        raise ValueError("Rating coding differs")
    panels,counts = {},{}
    seen = set()
    for name,raw in zip(("novice","expert"),exports,strict=True):
        reader = csv.reader(io.TextIOWrapper(io.BytesIO(raw),encoding="utf-8-sig",newline=""))
        fields = next(reader)
        next(reader)
        next(reader)
        cols = [fields.index(f"{i}_rating_1") for i in items]
        stats = dict(rows=0,progress_excluded=0,author_excluded=0,incomplete=0,missing=0)
        records = []
        for row in reader:
            stats["rows"] += 1
            progress = row[fields.index("Progress")]
            if not progress.isdecimal():
                raise ValueError("Unexpected progress")
            if int(progress)<=90:
                stats["progress_excluded"] += 1
                continue
            key = row[fields.index("id")].strip()
            if name=="expert" and key==excluded:
                stats["author_excluded"] += 1
                continue
            if not key or key in seen:
                raise ValueError("Missing or duplicate eligible ID: "+name)
            seen.add(key)
            values = [row[j] for j in cols]
            if any(v and v not in codes[0] for v in values):
                raise ValueError("Unexpected beauty coding")
            if "" in values:
                stats["missing"] += values.count("")
                stats["incomplete"] += 1
                continue
            records.append([codes[0][v] for v in values])
        counts[name] = dict(stats,retained=len(records))
        panels[name] = np.array(records)
    return panels,counts


def summary(v):
    ok = np.isfinite(v[1:])
    return dict(point=float(v[0]) if np.isfinite(v[0]) else None,
                ci95=np.percentile(v[1:][ok],[2.5,97.5]).tolist() if ok.any() else None,
                undefined=int((~ok).sum()))


def directions(x):
    i,j = np.triu_indices(10,1)
    return np.sign(x[...,i]-x[...,j])


def agreement(a,b):
    return dict(same=int((a*b>0).sum()),opposite=int((a*b<0).sum()),
                one_tie=int(((a==0)^(b==0)).sum()),two_ties=int(((a==0)&(b==0)).sum()))


def describe(x):
    a,b = x[::2],x[1::2]
    means = x.mean(axis=0)
    return dict(ratings=np.bincount(x.ravel(),minlength=8)[1:].tolist(),
                mean_bins=np.histogram(means,bins=np.arange(.5,8))[0].tolist(),
                mean_range=[float(means.min()),float(means.max())],
                floor=int((means==1).sum()),ceiling=int((means==7).sum()),
                halves=agreement(directions(a.sum(axis=0)),directions(b.sum(axis=0))),
                drift=float(np.abs(a.mean(axis=0)-b.mean(axis=0)).mean()))


def partition(a,b):
    return dict(right=int((a*b>0).sum()),wrong=int((a*b<0).sum()),
                prediction_ties=int(((a!=0)&(b==0)).sum()),reference_ties=int((a==0).sum()))


def evaluate(rows,panels,counts):
    rng = np.random.default_rng(80159)
    samples = {}
    for name in ("novice","expert"):
        x = panels[name]
        if x.shape!=(20,20):
            raise ValueError("Changed panel shape")
        weights = rng.multinomial(20,[.05]*20,4000)
        samples[name] = np.vstack([x.sum(axis=0),weights@x])
    blocks,credits = {},[]
    for index,ids in enumerate(design(rows)["development"]):
        sl = slice(index*10,index*10+10)
        target = directions(samples["expert"][:,sl])
        predictors = {k:directions(np.array([rows[i-1][k] for i in ids]))[None,:] for k in FEATURES}
        predictors["novice"] = directions(samples["novice"][:,sl])
        predictors["constant"] = np.zeros((1,45),dtype=int)
        denom = (target!=0).sum(axis=1)
        with np.errstate(invalid="ignore"):
            scores = {k:.5+.5*(target*b).sum(axis=1)/denom for k,b in predictors.items()}
        credits.append(scores)
        experts = panels["expert"][:,sl]
        focal = directions(experts)
        other = directions(experts.sum(axis=0)-experts)
        block = dict(panels={k:describe(x[:,sl]) for k,x in panels.items()},
                     expert_leave_one_out=partition(focal,other),unavailable=0,
                     methods={k:dict(partition(target[0],b[0]),credit=summary(scores[k]))
                              for k,b in predictors.items()})
        blocks[("high","low")[index]] = block
    pooled = {k:(credits[0][k]+credits[1][k])/2 for k in credits[0]}
    gaps = {k:summary(pooled["novice"]-v) for k,v in pooled.items() if k!="novice"}
    passed = all(gaps[k]["ci95"][0]>0 and all(c["novice"][0]>c[k][0] for c in credits)
                 for k in ("ink_pixels","constant"))
    return dict(eligibility=counts,blocks=blocks,pooled={k:summary(v) for k,v in pooled.items()},
                novice_minus=gaps,screen=passed)


if __name__=="__main__":
    inventory,script,novice,expert = map(Path,sys.argv[1:])
    rows = json.loads(inventory.read_bytes())
    result = evaluate(rows,*collect(rows,script.read_bytes(),[novice.read_bytes(),expert.read_bytes()]))
    print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))
