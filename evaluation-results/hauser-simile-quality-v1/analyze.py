"""Local-only HAUSER development partition. Never emit text, keys or ratings."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import sys

SOURCE = "9f48b011352d3832cd9ad1779df30790d804f02de39ea7a9a8b99f2f7e283ea5"
SALT = b"cwr-hauser-within-source-v1\0"


def partition(path):
    if sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Source differs")
    groups = defaultdict(list)
    candidates = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i,r in enumerate(csv.DictReader(f)):
            groups[r["literal_sentences"]].append(i)
            candidates.add(r["similes"])
    if len(candidates)!=150 or Counter(map(len,groups.values()))!={1:2,2:7,3:14,4:13,5:8}:
        raise ValueError("Source inventory differs")
    selected, reserve = [], []
    for n in range(2,6):
        ordered = sorted((k for k in groups if len(groups[k])==n),
                         key=lambda k:sha256(SALT+k.encode()).digest())
        cut = {2:4,3:7,4:6,5:4}[n]
        selected.extend(groups[k] for k in ordered[:cut])
        reserve.extend(groups[k] for k in ordered[cut:])
    def describe(scope):
        return dict(groups=len(scope), candidates=sum(map(len,scope)),
                    pairs=sum(len(g)*(len(g)-1)//2 for g in scope),
                    index_sha256=sha256(json.dumps(scope,separators=(",",":")).encode()).hexdigest())
    return selected, dict(source=SOURCE, development=describe(selected),
                          reserve=describe(reserve), singleton_groups=2)


def scores(r):
    values = {k:F(r[k]) for k in ("BERTS_large","BLEU2","rouge2","meteor","relevance_KB",
                                   "relevance_COMET","consistency_emo","consistency_mnli")}
    values["quality"] = (3*values["relevance_KB"]+2*values["consistency_mnli"]+values["consistency_emo"])/6
    a,b = [set(re.findall(r"\w+",r[k].casefold())) for k in ("similes","literal_sentences")]
    values.update(negative_perplexity=-F(r["fluency"]), words=len(r["similes"].split()),
                  jaccard=F(len(a&b),len(a|b)), constant=0)
    ratings = [F(r[f"label{i}_q"]) for i in range(1,4)]
    if any(v not in range(1,6) for v in ratings):
        raise ValueError("Invalid quality rating")
    return values, [sum(ratings)/3, *ratings]


def evaluate(groups, values, column):
    import numpy as np
    methods = list(next(iter(values.values()))[0])
    pairs = Counter()
    outcomes = {k:Counter() for k in methods}
    grid = []
    for group in groups:
        credits = []
        for i,j in combinations(group,2):
            a,x = values[i]
            b,y = values[j]
            diff = x[column]-y[column]
            if not diff:
                pairs["reader_ties"] += 1
                continue
            pairs["strict"] += 1
            row = []
            for k in methods:
                d = diff*(a[k]-b[k])
                outcomes[k]["correct" if d>0 else "wrong" if d<0 else "tie"] += 1
                row.append(1 if d>0 else 0 if d<0 else .5)
            credits.append(row)
        if credits:
            grid.append(np.mean(credits,axis=0))
    if sum(pairs.values())!=101 or not grid:
        raise ValueError("Pair coverage differs")
    grid = np.array(grid)
    weights = np.random.default_rng(5505).multinomial(len(grid), np.full(len(grid),1/len(grid)),10000)
    draws = np.vstack((grid.mean(axis=0), weights@grid/len(grid)))

    def interval(series):
        return [float(series[0]),*np.percentile(series[1:],[2.5,97.5]).tolist()]

    results = {}
    for k,v in zip(methods,draws.T,strict=True):
        results[k] = dict(credit=interval(v), **{s:outcomes[k][s] for s in ("correct","tie","wrong")})
    references = [v[column] for _,v in values.values()]
    return dict(groups=len(grid), **pairs, floor=references.count(1), ceiling=references.count(5),
                quality_minus_berts=interval(draws[:,methods.index("quality")]-draws[:,methods.index("BERTS_large")]),
                methods=results)


def analyze(path):
    selected, inventory = partition(path)
    if inventory["development"]["index_sha256"] != "fe71b1a46c9b8151235eb63b493fcb6ee731b9ad74ee4d30228e287eaa584e79":
        raise ValueError("Development split changed")
    ids = {i for g in selected for i in g}
    with path.open(encoding="utf-8-sig", newline="") as f:
        values = {i:scores(r) for i,r in enumerate(csv.DictReader(f)) if i in ids}
    if len(values)!=73:
        raise ValueError("Incomplete predictions")
    return dict(inventory=inventory,missing=0,seed=5505,draws=10000,
                results={key:evaluate(selected,values,i) for i,key in enumerate(("mean","label1","label2","label3"))})


if __name__=="__main__":
    print(json.dumps(analyze(Path(sys.argv[1])),sort_keys=True,indent=2,allow_nan=False))
