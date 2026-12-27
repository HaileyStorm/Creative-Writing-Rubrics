"""Does normalizing by assessed answers improve reader ordering?"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys

import numpy as np

from one_change import counts, psych, transfer
from transport import dryad, panel, mean

HERE = Path(__file__).resolve().parent
BASE = ("pooled","fixed","assessed","balanced","cwr","words","constant")
SCALES = dict(pooled=(0,1),fixed=(0,1),assessed=(0,12),balanced=(0,1),cwr=(0,100),
              effect=(0,1),pds=(1,5),gpt4=(1,5),gpt35=(1,5))


def attach(row, bank):
    parts = counts(bank)
    yes = sum(y for y,n in parts)
    assessed = sum(n for y,n in parts)
    if row["pooled"]!=F(yes,assessed) or row["balanced"]!=mean(F(y,n) for y,n in parts):
        raise ValueError("Facet replay differs")
    row.update(fixed=F(yes,12),assessed=assessed,constant=0)


def depth(root):
    groups = panel(root)
    base = root/"psychdepth-practical-20261208"
    inv = json.loads(psych.read(base/"verified-predictions/manifest-known-through-061.json",psych.INVENTORY))
    pins = {r["case"]:r["sha256"] for r in inv["records"]}
    queue = json.loads(psych.read(root/"psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json",psych.QUEUE))
    meta = {r["ordinal"]:r for r in queue["entries"]}
    source = runpy.run_path(str(HERE.parent/"hbq-psychdepth-author-pds-20261214"/"composite_personas.py"))
    authors = {}
    for name,(file,pin,model) in source["FILES"].items():
        authors[name] = defaultdict(list)
        for entry in source["table"](psych.read(root/"psychdepth-author-pds-20261214"/file,pin)):
            if entry["llm_annotator"]!=model:
                raise ValueError("Unmatched model")
            authors[name][entry["story_id"]].append(entry)
    for group in groups:
        for r in group:
            case = "case-%03d"%r["case"]
            saved = json.loads(psych.read(base/"verified-predictions"/(case+".json"),pins[r["case"]]))
            score = json.loads(psych.read(base/case/"cwr-run/score.json",saved["cwr_local_replay"]["score_sha256"]))
            attach(r,{q["question_id"]:q["verdict"] for d in score["domains"] for q in d["questions"]})
            q = meta[r["case"]]
            for name,by_story in authors.items():
                rows = by_story[q["story_id"]]
                if (sorted(x["participant_id"] for x in rows)!=["0","1","2"] or
                        any(x[k]!=q[k] for x in rows for k in ("strategy","model_short"))):
                    raise ValueError("Unmatched historical panel")
                r[name] = mean(F(x[k]) for x in rows for k in source["FIELDS"])
    return groups


def development(replay,root):
    rows,targets = dryad(replay,root)
    saved = json.loads(transfer.checked(replay,transfer.PINS["replay"]))
    dev = {r["pass_id"]:r for r in saved["endpoint_sol_rows"] if r["partition"]=="DEV"}
    keys = json.loads(transfer.checked(root/"dryad-sol-dev30-328/private-panel.json",transfer.PINS["panel"]))
    for row,key in zip(rows,keys,strict=True):
        attach(row,{q["question_id"]:q["verdict"] for q in dev[key["pass_id"]]["canonical_verdicts"]})
    return rows,targets


def scales(rows,methods):
    out = {}
    for k in methods:
        values = [r[k] for r in rows]
        result = dict(items=len(values),distinct=len(set(values)))
        if k in SCALES:
            lo,hi = SCALES[k]
            if not all(lo<=x<=hi for x in values):
                raise ValueError("Score outside declared scale")
            result.update(bounds=[lo,hi],floor=values.count(lo),ceiling=values.count(hi),
                          near_floor=sum(10*(x-lo)<=hi-lo for x in values),
                          near_ceiling=sum(10*(hi-x)<=hi-lo for x in values))
        out[k] = result
    return out


def compare(groups,methods,story_draws):
    ties,changes = Counter(),Counter()
    grids = []
    human_ties = pairs = 0
    kinds = ("introduced","suppressed","reversed","unchanged")
    for group in groups:
        grid = []
        for a,b in combinations(group,2):
            pairs += 1
            order = np.array([psych.sign(a[k],b[k]) for k in methods])
            ties.update(k for k,v in zip(methods,order) if not v)
            u,v = order[:2]
            kind = "unchanged" if u==v else "introduced" if not v else "suppressed" if not u else "reversed"
            changes[kind] += 1
            truth = np.array([psych.sign(x,y) for x,y in zip(a["labels"],b["labels"],strict=True)])
            human_ties += int((truth==0).sum())
            credits = (1+truth[:,None]*order)/2
            split = (credits[:,0]-credits[:,1])[:,None]*np.array([kind==s for s in kinds])
            grid.append(np.column_stack((credits,split)))
        grids.append(np.array(grid))
    rng = np.random.default_rng(20261223)
    if story_draws:
        n = len(groups[0])
        i,j = np.triu_indices(n,1)
        w = rng.multinomial(n,np.full(n,1/n),10000)
        weights = np.vstack((np.ones(pairs),w[:,i]*w[:,j]))
        estimates = weights@grids[0][:,0,:]/weights.sum(axis=1,keepdims=True)
    else:
        data = np.array([x.mean(axis=0) for x in grids])
        p = rng.integers(len(groups),size=(10000,len(groups),1))
        r = rng.integers(5,size=(10000,1,5))
        estimates = np.vstack((data.mean(axis=(0,1)),data[p,r].mean(axis=(1,2))))
    def interval(x):
        return [float(x[0]),*np.percentile(x[1:],[2.5,97.5]).tolist()]
    results = {k:dict(ties=ties[k],credit=interval(x),pooled_minus=interval(estimates[:,0]-x))
               for k,x in zip(methods,estimates.T[:len(methods)],strict=True)}
    contributions = {k:dict(pairs=changes[k],gain=interval(x))
                     for k,x in zip(kinds,estimates.T[len(methods):],strict=True)}
    if not np.allclose(estimates[:,0]-estimates[:,1],estimates[:,len(methods):].sum(axis=1)):
        raise ValueError("Unexplained difference")
    return dict(pairs=pairs,human_ties=human_ties,methods=results,changes=contributions)


def analyze(visual,replay,root):
    groups = depth(visual)
    methods = (*BASE,"effect","pds","gpt4","gpt35")
    out = dict(psychdepth=compare(groups,methods,False),
               psychdepth_scales=scales([r for g in groups for r in g],methods))
    rows,targets = development(replay,root)
    out["dryad_scales"] = scales(rows,BASE)
    for axis,values in targets.items():
        out[axis] = compare([[dict(r,labels=[v]) for r,v in zip(rows,values,strict=True)]],BASE,True)
    return out


if __name__=="__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),indent=2,sort_keys=True,allow_nan=False))
