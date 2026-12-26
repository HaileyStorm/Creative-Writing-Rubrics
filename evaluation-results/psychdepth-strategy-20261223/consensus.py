"""Does a method agree with a fifth reader when the other four agree?"""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

import analyze
from facets import attach
from domain_votes import LOADER

METHODS = ("cwr", "balanced", "effect", "mechanics", "pds", "words", "peers")


def partition(groups):
    panels = defaultdict(lambda: defaultdict(list))
    for premise, stories in groups.items():
        for a, b in combinations(stories, 2):
            gaps = [x-y for x, y in zip(a["labels"], b["labels"], strict=True)]
            orders = [analyze.sign(a[k], b[k]) for k in METHODS[:-1]]
            for j, gap in enumerate(gaps):
                other = gaps[:j] + gaps[j+1:]
                unanimous = min(other) > 0 or max(other) < 0
                peer = analyze.sign(sum(other), 0)
                truth = analyze.sign(gap, 0)
                pred = np.array([*orders, peer])
                slot = (a["case"], b["case"], truth, pred)
                labels = ["all", "unanimous" if unanimous else "other"]
                if unanimous:
                    labels.append("same" if a["profile"] == b["profile"] else "different")
                    labels.append({1: "longer", -1: "shorter", 0: "equal"}[peer*orders[-1]])
                for label in labels:
                    panels[label][premise].append(slot)
    return panels


def summarize(panel, full):
    rows = [slot for slots in panel.values() for slot in slots]
    stories = {i for a,b,_,_ in rows for i in (a,b)}
    pairs = {(a,b) for a,b,_,_ in rows}
    grid = np.array([np.mean([(1+truth*pred)/2 for _,_,truth,pred in slots], axis=0)
                     for slots in panel.values()])
    n = len(grid)
    rng = np.random.default_rng(20261226)
    sample = rng.integers(n, size=(10000,n))
    draws = grid[sample].mean(axis=1)
    point = grid.mean(axis=0)
    # Filtering within each premise and then re-equalizing can give one
    # qualifying slot the weight of an entire premise. Also condition the
    # original slot weights directly, without restoring the premise margins.
    sizes = np.array([len(slots) for slots in panel.values()])
    mass = sizes / np.array([len(full[k]) for k in panel])
    conditioned = np.average(grid, axis=0, weights=mass)
    weighted = (grid * mass[:, None])[sample].sum(axis=1) / mass[sample].sum(axis=1)[:, None]
    pooled = np.average(grid, axis=0, weights=sizes)

    def stats(i, base=None):
        def contrast(x):
            return x[...,i] if base is None else x[...,i]-x[...,base]
        out = dict(point=float(contrast(point)))
        if n > 1:
            leave = contrast((point*n-grid)/(n-1))
            out.update(ci95=np.percentile(contrast(draws), [2.5,97.5]).tolist(),
                       omit_one=[float(leave.min()),float(leave.max())])
        return out

    results = {}
    for i, method in enumerate(METHODS):
        contrast = weighted[:, i] - weighted[:, 0]
        results[method] = dict(credit=stats(i), pooled=float(pooled[i]),
                               follows_longer=sum(int(pred[i]*pred[METHODS.index("words")]>0)
                                                  for _,_,_,pred in rows),
                               conditioned_minus_cwr_ci95=np.percentile(contrast, [2.5,97.5]).tolist(),
                               conditioned=float(conditioned[i]), minus_cwr=stats(i,0),
                               minus_words=stats(i,METHODS.index("words")),
                               ties=sum(int(pred[i]==0) for _,_,_,pred in rows))
    frequencies = Counter(Counter((a,b) for a,b,_,_ in rows).values())
    return dict(stories=len(stories), pairs=len(pairs), slots=len(rows), premises=n,
                slots_per_premise=sorted(sizes.tolist()), slots_per_pair=frequencies,
                mass=float(mass.sum()/len(full)),
                reader_ties=sum(truth==0 for _,_,truth,_ in rows), methods=results)


def main(root):
    analyze.read(Path(analyze.__file__), LOADER)
    groups = analyze.load(root)
    attach(root, groups)
    panels = partition(groups)
    results = {label:summarize(panel, panels["all"]) for label,panel in panels.items()}
    all_slots = results["all"]
    if (all_slots["pairs"],all_slots["slots"],all_slots["reader_ties"]) != (110,550,29):
        raise ValueError("Historical support differs")
    for whole, parts in (("all", ("unanimous","other")), ("unanimous", ("same","different")),
                         ("unanimous", ("longer","shorter","equal"))):
        if sum(results[k]["slots"] for k in parts if k in results) != results[whole]["slots"]:
            raise ValueError("Incomplete selection")
    print(json.dumps(results, sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
