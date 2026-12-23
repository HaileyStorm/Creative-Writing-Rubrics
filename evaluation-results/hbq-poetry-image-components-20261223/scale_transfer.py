"""Fit on one exposed on006648 panel, evaluate the other; no held study access."""
from itertools import combinations
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import image_components as source
from vividness_resolution import LOADER

METHODS = ("canonical", "confidence", "direct", "words")


def load(args, spec):
    pred = json.loads(source.checked(args.studies/spec[0]/"predictions-v1.private.json",spec[4]))
    rows = source.panel(args,spec)
    x = np.array([[float(r["canonical"])/100, float(r["confidence"]),
                   (float(r["direct"])-1)/6, r["words"]] for r in rows])
    y = np.array([float((r["reader"]-1)/6) for r in rows])
    return x,y,{(k,r[k]) for r in pred["rows"] for k in ("item_id","story_sha256")}


def evaluate(train, test, rng):
    x,y = train
    u,v = test
    # Replicate zero is the original split. Refit on each resampled training panel.
    def samples(n):
        return np.vstack([np.arange(n),rng.integers(n,size=(4000,n))])
    i,j = samples(len(y)),samples(len(v))
    target = v[j]
    preds = {"median":np.broadcast_to(np.median(y[i],axis=1)[:,None],j.shape),
             "raw_direct":u[j,2], "raw_confidence":u[j,1], "raw_canonical":u[j,0]}
    fits = {}
    for k,name in enumerate(METHODS):
        values = x[i,k]
        centered = values-values.mean(axis=1,keepdims=True)
        cov = (centered*(y[i]-y[i].mean(axis=1,keepdims=True))).sum(axis=1)
        var = (centered**2).sum(axis=1)
        slope = np.maximum(0,np.divide(cov,var,out=np.zeros_like(var),where=var>1e-20))
        intercept = y[i].mean(axis=1)-slope*values.mean(axis=1)
        preds[name] = np.clip(intercept[:,None]+slope[:,None]*u[j,k],0,1)
        fits[name] = dict(slope=float(slope[0]),intercept=float(intercept[0]),
                          constant_refits=int(sum(slope[1:]==0)))
    errors = {k:np.abs(p-target).mean(axis=1) for k,p in preds.items()}
    a,b = np.array([(a,b) for a,b in combinations(range(len(v)),2) if v[a]!=v[b]]).T
    result = {}
    for k,p in preds.items():
        q = p[0]
        signs = np.sign(q[a]-q[b])*np.sign(v[a]-v[b])
        curve = []
        for level in range(3):
            mask = np.searchsorted([.5,.75],q,side="right")==level
            point = dict(n=int(mask.sum()))
            if mask.sum()>=3:
                point.update(predicted=float(q[mask].mean()),observed=float(v[mask].mean()))
            curve.append(point)
        gaps = {}
        for control in ("median","direct","raw_direct","raw_confidence"):
            if k==control:
                continue
            delta = errors[k]-errors[control]
            gaps[control] = dict(point=float(delta[0]),interval=np.quantile(delta[1:],[.025,.975]).tolist())
        result[k] = dict(mae=float(errors[k][0]),mse=float(np.mean((q-v)**2)),bias=float(np.mean(q-v)),
                         credit=float(.5+.5*signs.mean()),ties=int(sum(signs==0)),
                         exact_floor=int(sum(q==0)),exact_ceiling=int(sum(q==1)),
                         near_floor=int(sum(q<=.1)),near_ceiling=int(sum(q>=.9)),
                         calibration=curve,mae_minus=gaps)
    return dict(training=len(y),test=len(v),strict_pairs=len(a),fits=fits,methods=result)


if __name__=="__main__":
    source.checked(Path(source.__file__),LOADER)
    args = SimpleNamespace(live=Path(sys.argv[1]),studies=Path(sys.argv[2]))
    a,b = [load(args,s) for s in source.SOURCES[2:]]
    if a[2]&b[2] or any(len(ids)!=2*len(y) for _,y,ids in (a,b)):
        raise ValueError("Overlapping or duplicated poems")
    rng = np.random.default_rng(20261223)
    print(json.dumps(dict(loader=LOADER,seed=20261223,draws=4000,bin_edges=[0,.5,.75,1],
                          sensory_to_expansion=evaluate(a[:2],b[:2],rng),
                          expansion_to_sensory=evaluate(b[:2],a[:2],rng)),
                     sort_keys=True,indent=2,allow_nan=False))
