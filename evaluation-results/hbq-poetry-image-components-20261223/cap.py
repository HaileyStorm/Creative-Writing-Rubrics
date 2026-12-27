"""How much of the separate imagery judgment can three saved inputs recover?"""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np

from image_components import LEAVES, SOURCES, panel
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"hbq-graded-imagery-41-20261223"))
from combine import REPEAT
from repeat_metrics import FIRST, DRAWS, interval, load, matched_inputs, measure, support


def project(row, states):
    direct = row["direct"]
    if direct not in range(1,8):
        raise ValueError("Invalid vividness score")
    rounded = (0,1,1,2,3,3,4)[int(direct)-1]
    concrete,relation = states
    row.update(rounded=rounded,capped=min(rounded,1 if concrete=="NO" else 4,
                                        2 if relation=="NO" else 4),
               inputs=(direct,concrete,relation))


def triggers(rows):
    return dict(concrete_no=sum(x["inputs"][1]=="NO" for x in rows),
                relation_no=sum(x["inputs"][2]=="NO" for x in rows),
                high=sum(x["direct"]>=5 for x in rows),
                high_both_yes=sum(x["direct"]>=5 and x["inputs"][1:]==("YES","YES") for x in rows),
                changed=sum(x["capped"]!=x["rounded"] for x in rows))


def historical(rows):
    for r in rows:
        project(r,r["states"])
    n = len(rows)
    pairs = [(a,b) for a in range(n) for b in range(n) if rows[a]["reader"]>rows[b]["reader"]]
    i,j = np.array(pairs).T
    draws = np.random.default_rng(20261223).multinomial(n,np.full(n,1/n),DRAWS)
    weights = np.vstack([np.ones(len(i)),draws[:,i]*draws[:,j]])
    scores,methods = {},{}
    for key,bounds in (("capped",(0,4)),("rounded",(0,4)),("direct",(1,7)),
                       ("canonical",(0,100)),("words",None)):
        x = [r[key] for r in rows]
        z = np.array([(x[a]>x[b])-(x[a]<x[b]) for a,b in pairs])
        with np.errstate(invalid="ignore"):
            scores[key] = .5+.5*(weights@z)/weights.sum(axis=1)
        methods[key] = dict(credit=interval(scores[key]),capped_minus=interval(scores["capped"]-scores[key]),
                            ties=int((z==0).sum()),scale=support(x,*bounds) if bounds else None)
    return dict(items=n,strict=len(i),triggers=triggers(rows),methods=methods)


def fidelity(rows):
    cells = defaultdict(Counter)
    for r in rows:
        cells[r["inputs"]][r["graded"]] += 1
    clashes = sum(a["inputs"]==b["inputs"] and a["graded"]!=b["graded"]
                  for a,b in combinations(rows,2))
    return dict(items=len(rows),cells=len(cells),clashes=clashes,
                best_exact=sum(max(c.values()) for c in cells.values()),
                rounded_exact=sum(r["rounded"]==r["graded"] for r in rows),
                capped_exact=sum(r["capped"]==r["graded"] for r in rows),
                triggers=triggers(rows))


def analyze(live,studies):
    args = SimpleNamespace(live=live,studies=studies)
    earlier = {s[0]:historical(panel(args,s)) for s in SOURCES}
    root = studies/"on006648-imagery-graded-20261223"
    paths = [root/name for name in ("predictions-v1.private.json","repeat-v1.private.json")]
    a,b,votes,_ = matched_inputs(*paths,root/"reader-means-v1.private.json",REPEAT)
    for path,pin,rows in zip(paths,(FIRST,REPEAT),(a,b),strict=True):
        for saved,r in zip(load(path,pin)["rows"],rows,strict=True):
            project(r,[saved["cwr"]["states"]["form.poetry.general_poetry."+k] for k in LEAVES])
    scales = dict(capped=(0,4),rounded=(0,4),graded=(0,4),direct=(1,7),cwr=(0,100))
    same = [(x,y) for x,y in zip(a,b,strict=True) if x["inputs"]==y["inputs"]]
    pooled = fidelity(a+b)
    del pooled["clashes"]  # Only count within-pass pairs.
    return dict(earlier=earlier,first=fidelity(a),repeat=fidelity(b),pooled=pooled,
                same_inputs=len(same),changed_despite_same=sum(x["graded"]!=y["graded"] for x,y in same),
                paired=measure(a,b,votes,scales=scales,baseline="capped"))


if __name__=="__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),indent=2,allow_nan=False,sort_keys=True))
