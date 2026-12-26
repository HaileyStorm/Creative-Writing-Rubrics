"""Enumerate reader-disjoint splits, weighting each focal comparison equally."""
from collections import Counter, defaultdict
from itertools import combinations, product
import json
import sys

import numpy as np

from analyze import AXES, SEED
from design import partition, read, PINS, TEAMS

METHODS = ("craft", *AXES)


def collect(paths):
    groups, _ = partition(paths)
    panels = defaultdict(lambda: defaultdict(dict))
    for model, path in zip(PINS, paths, strict=True):
        for r in read(path, model):
            case = model, r["story_id"]
            if groups[case] >= 55 or r["team"] not in TEAMS:
                continue
            scores = [int(r[k]) for k in AXES]
            if not all(1 <= x <= 5 for x in scores):
                raise ValueError("Out of range")
            panels[case][r["team"]][r["workerId"]] = np.array([sum(scores[:3]), *scores])
    for case, panel in sorted(panels.items()):
        draft, edit = (panel[t] for t in TEAMS)
        for reader in sorted(draft.keys() & edit.keys()):
            a, b = draft.keys()-{reader}, edit.keys()-{reader}
            shared = a & b
            splits = []
            for x, y in product(combinations(sorted(a), 2), combinations(sorted(b), 2)):
                if shared.intersection(x) != shared.intersection(y):
                    continue
                splits.append([[sum(draft[k] for k in u), sum(edit[k] for k in v)]
                               for u,v in ((x,y), (a-set(x), b-set(y)))])
            target = np.sign(edit[reader][METHODS.index("share")]-draft[reader][METHODS.index("share")])
            yield case[0], groups[case], target, np.array(splits)


def interval(x):
    return dict(point=float(x[0]), ci95=np.percentile(x[1:], [2.5, 97.5]).tolist())


def summarize(rows, sample):
    h = np.array([r[2] for r in rows])
    w = sample[:, [r[1] for r in rows]]
    strict = h != 0
    methods, utility, rates = {}, {}, {}
    def decision(name, use):
        rates[name] = 100*(w @ (use*h))/w.sum(axis=1)
        utility[name] = dict(selected=float(use.sum()), net_per_100=interval(rates[name]),
                             better=float(use[h>0].sum()), equal=float(use[h==0].sum()),
                             worse=float(use[h<0].sum()), missed=float((1-use[h>0]).sum()))

    decision("always", np.ones(len(rows)))
    decision("keep", np.zeros(len(rows)))
    for m, key in enumerate(METHODS):
        lo = 6 if key == "craft" else 2

        def stats(scores):
            x = scores[:,:,:,m]
            delta = x[:,:,1]-x[:,:,0]
            a,b = np.sign(delta).T
            return [(a*b > 0).mean(), (a*b < 0).mean(), ((a==0) ^ (b==0)).mean(),
                    ((a==0) & (b==0)).mean(), (a+b).mean()/2, (a*(a==b)).mean(),
                    ((a>0) & (b>0)).mean(), (delta.sum(axis=1)>0).mean(),
                    abs(x[:,0]-x[:,1]).mean()*100/(4*lo), (x==lo).mean(), (x==5*lo).mean()]

        stable, reverse, one, both, order, shared, use, full, drift, floor, ceiling = np.array(
            [stats(r[3]) for r in rows]).T
        net = (w @ (shared*h))/(w @ strict)
        methods[key] = dict(stable=float(stable.sum()), reverse=float(reverse.sum()),
                            one_tie=float(one.sum()), both_tied=float(both.sum()),
                            credit=float(.5+.5*(order*h).sum()/strict.sum()),
                            right_twice=float(((stable+shared*h)/2)[strict].sum()),
                            wrong_twice=float(((stable-shared*h)/2)[strict].sum()),
                            net_stable=interval(net), drift_pct=float(drift.mean()),
                            floor_rate=float(floor.mean()), ceiling_rate=float(ceiling.mean()))
        decision(key+"_both", use)
        decision(key+"_full", full)

    gaps = {k: interval(rates["craft_both"]-rates[k]) for k in ("craft_full","share_both","always")}
    return dict(slots=len(rows), strict=int(strict.sum()), splits=Counter(len(r[3]) for r in rows),
                methods=methods, decisions=utility, craft_both_minus=gaps,
                exploratory_share_full_minus_always=interval(rates["share_full"]-rates["always"]))


def analyze(paths):
    rows = list(collect(paths))
    if len(rows)!=349 or sum(r[2]!=0 for r in rows)!=157:
        raise ValueError("Different panel")
    rng = np.random.default_rng(SEED)
    sample = np.vstack([np.ones(55), rng.multinomial(55, [1/55]*55, 4000)])
    pooled = summarize(rows, sample)
    models = {k:summarize([r for r in rows if r[0]==k], sample) for k in PINS}
    passed = all(v["ci95"][0]>0 and all(m["craft_both_minus"][k]["point"]>0 for m in models.values())
                 for k,v in pooled["craft_both_minus"].items())
    return dict(pooled=pooled, generators=models, passed=passed, draws=4000, seed=SEED)


if __name__ == "__main__":
    print(json.dumps(analyze(sys.argv[1:]), sort_keys=True, indent=2, allow_nan=False))
