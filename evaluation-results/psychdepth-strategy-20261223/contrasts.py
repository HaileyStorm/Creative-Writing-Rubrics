"""Do relative craft strengths align beyond a common story-level shift?"""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

from specificity import FILES, panel, sign

SEED = 20261223


def compare(groups, primary):
    contrasts = [(1,3)] if primary else list(combinations(range(5), 2))
    grid = defaultdict(list)
    counts = defaultdict(Counter)
    splits = Counter()
    for group in groups.values():
        cells = defaultdict(list)
        for a,b in combinations(group, 2):
            for i,j in contrasts:
                def shift(x, y, left=i, right=j):
                    return (x[left]-y[left])-(x[right]-y[right])

                h = np.array([shift(x,y) for x,y in zip(a["human"], b["human"], strict=True)])
                truth = np.sign(h)
                predictions = {k: np.full(5, sign(shift(a[k], b[k]), 0))
                               for k in ("adapted_pds", *FILES)}
                if primary:
                    predictions["proxy"] = np.full(5, sign(shift(a["proxy"], b["proxy"], 0, 1), 0))
                predictions["peers"] = np.sign(h.sum()-h)
                for k, order in predictions.items():
                    status = truth*order
                    cells[k].append((status+1)/2)
                    counts[k].update(correct=int(sum(status>0)), wrong=int(sum(status<0)),
                                     reader_tie=int(sum(truth==0)), prediction_tie=int(sum(order==0)),
                                     both_tied=int(sum((truth==0)&(order==0))))
                for focal, target in enumerate(truth):
                    others = np.delete(h, focal)
                    for second in (1,2,3):
                        first = others[0]+others[second]
                        x,y = np.sign(first), np.sign(others.sum()-first)
                        if x*y>0:
                            splits["stable"] += 1
                            if target:
                                splits["correct" if x==target else "wrong"] += 1
                        else:
                            splits["reversed" if x*y<0 else "one_tie" if x or y else "both_tied"] += 1
                        if target:
                            splits["strict"] += 1
        for k, rows in cells.items():
            grid[k].append(np.mean(rows, axis=0))

    rng = np.random.default_rng(SEED)
    p = rng.integers(10, size=(10000,10,1))
    r = rng.integers(5, size=(10000,1,5))

    def estimate(x):
        if x.shape != (10,5):
            raise ValueError("Different premise or reader panel")
        return dict(point=float(x.mean()), ci95=np.percentile(x[p,r].mean(axis=(1,2)), [2.5,97.5]).tolist())

    scores = {k: np.array(v) for k,v in grid.items()}
    results = {k: dict(counts[k], credit=estimate(v)) for k,v in scores.items()}
    splits["net"] = (splits["correct"]-splits["wrong"])/splits["strict"]
    out = dict(methods=results, panel_pairs=splits)
    if primary:
        gaps = {k: estimate(scores["proxy"]-v) for k,v in scores.items() if k != "proxy"}
        gaps["constant"] = estimate(scores["proxy"]-.5)
        out.update(proxy_minus=gaps, passed=all(gaps[k]["ci95"][0]>0 for k in ("constant","adapted_pds")))
    return out


if __name__ == "__main__":
    groups = panel(Path(sys.argv[1]))
    print(json.dumps(dict(primary=compare(groups, True), all_contrasts=compare(groups, False),
                          draws=10000, seed=SEED), sort_keys=True, indent=2, allow_nan=False))
