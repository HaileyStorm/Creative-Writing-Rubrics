"""Evaluate the committed predictions without reading held-out outcomes into the analysis."""
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

from predict import checked, development

PIN = "7c0f539c9341a47b6a2bd50e81c2ab4086ab3e58f9e8097decd4b7a7b3d8a8c8"
METHODS = ("minimum", "theme", "image", "mean", "maximum", "distinct", "mentions",
           "words", "constant", "visible")


def compare(rows, *, methods=METHODS, directions=("minimum", "visible"), include=None):
    counts = {k: Counter() for k in methods}
    changes = Counter()
    grid = []
    pairs = strict = 0
    for group in rows.values():
        scores = []
        for (a,x), (b,y) in combinations(group, 2):
            if include is not None and not include(x,y):
                continue
            pairs += 1
            if a == b:
                continue
            strict += 1
            signs = {}
            for key in methods:
                d = (a-b)*(x[key]-y[key])
                signs[key] = (d > 0)-(d < 0)
                counts[key][signs[key]] += 1
            m, n = (signs[k] for k in directions)
            changes["same" if m*n > 0 else "flip" if m*n < 0 else
                    "both_tied" if m == n else "one_tie"] += 1
            scores.append([.5+.5*signs[k] for k in methods])
        if scores:
            grid.append(np.mean(scores,axis=0))
    n = len(grid)
    if n < 2:
        raise ValueError("Insufficient informative prompts")
    w = np.random.default_rng(186).multinomial(n, [1/n]*n, 10000)
    draws = np.vstack((np.mean(grid,axis=0), w@grid/n))
    omitted = (np.sum(grid,axis=0)-grid)/(n-1)

    def interval(v):
        return [float(v[0]), *np.percentile(v[1:], [2.5,97.5]).tolist()]

    results = {}
    for k,v,u in zip(methods,draws.T,omitted.T,strict=True):
        results[k] = dict(counts=[counts[k][i] for i in (1,0,-1)], credit=interval(v),
                          omit_range=[min(u),max(u)])
        results[k][methods[0]+"_minus"] = interval(draws[:,0]-v)
    return dict(methods=results, informative=n, strict=strict, tied=pairs-strict, changes=changes)


def inputs(source, predictions):
    rows = development(source)
    values = json.loads(checked(predictions, PIN), parse_float=Decimal)["rows"]
    if rows.keys() != values.keys():
        raise ValueError("Incomplete prediction set")
    primary, secondary = defaultdict(list), defaultdict(list)
    counts, endpoints = Counter(), Counter()
    for i,r in rows.items():
        flags = [Decimal(r[k]) for k in r if k not in ("poem","prompt")]
        if not set(flags) <= {0,1} or sum(flags) not in (0,1,2):
            raise ValueError("Unexpected annotation")
        x = values[i]
        endpoints[x["distinct"]] += 1
        if not sum(flags):
            counts[-1] += 1
            continue
        target = 0 if not Decimal(r["metaphorical"]) else 3-int(sum(flags))
        counts[target] += 1
        a,b = x["theme"],x["image"]
        x.update(index=i, minimum=min(a,b), maximum=max(a,b), mean=(a+b)/2, constant=0,
                 visible=min(x["theme_visible"], x["image_visible"]))
        secondary[r["prompt"]].append((target,x))
        if target != 1:
            primary[r["prompt"]].append((target,x))
    return primary, secondary, endpoints, counts


def analyze(source, predictions):
    primary, secondary, endpoints, counts = inputs(source, predictions)
    main = compare(primary)
    scores = main["methods"]
    passed = (main["informative"] >= 5 and scores["minimum"]["credit"][0] >= .65
              and all(scores[k]["minimum_minus"][0] >= .03 for k in METHODS[1:])
              and all(scores[k]["minimum_minus"][1] > 0 for k in ("words","distinct")))
    return dict(primary=main, secondary=compare(secondary), passed=passed,
                items=sum(counts.values()), distinct_mentions=endpoints, reference=counts)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path, sys.argv[1:])), indent=2, sort_keys=True, allow_nan=False))
