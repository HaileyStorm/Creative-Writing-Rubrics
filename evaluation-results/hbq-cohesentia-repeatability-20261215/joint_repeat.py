"""Paired repeatability, discrimination and reader agreement on the same stories."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
source = runpy.run_path(str(HERE/"human-repeat-analysis.py"))
PINS = source["PINS"]
sign = source["sign"]


def analyze(repeat, plan, first, reference):
    cases = []
    for i, (item, row) in enumerate(zip(plan["cases"], repeat["rows"], strict=True), 1):
        n = item["source_ordinal"]
        old, ref = first["rows"][n-1], reference["rows"][n-1]
        if (row["ordinal"] != i or item["ordinal"] != i or item["stratum"] != row["stratum"]
                or any(not item[k] == old[k] == ref[k] for k in ("sourceKey","storyID"))
                or ref["holistic"]["state"] != "accepted"):
            raise ValueError("Invalid matched repeat")
        cases.append((row, F(str(ref["holistic"]["consensus"]))))
    if len({c["sourceKey"] for c in plan["cases"]}) != 12 or len(cases) != 12:
        raise ValueError("Expected 12 distinct stories")
    pairs = list(combinations(range(12), 2))
    a, b = np.array(pairs).T
    truth = np.array([sign(cases[i][1]-cases[j][1]) for i,j in pairs])
    strict = truth != 0
    rng = np.random.default_rng(20261223)
    w = np.zeros((10000,12), dtype=int)
    for group in ("below_ceiling","ceiling"):
        ids = [i for i,(r,_) in enumerate(cases) if r["stratum"] == group]
        if len(ids) != 6:
            raise ValueError("Expected two six-story strata")
        w[:,ids] = rng.multinomial(6,[1/6]*6,size=len(w))
    pair_w = w[:,a]*w[:,b]
    totals = pair_w.sum(axis=1)
    ref_total = pair_w[:,strict].sum(axis=1)
    ceiling = np.array([r["stratum"] == "ceiling" for r,_ in cases])
    masks = {"ceiling": ceiling[a] & ceiling[b], "below": ~ceiling[a] & ~ceiling[b],
             "across": ceiling[a] != ceiling[b]}
    strata = {key: dict(pairs=int(mask.sum()), strict=int((mask & strict).sum()), methods={})
              for key,mask in masks.items()}
    draws_by_group = {key: {} for key in masks}
    observed = json.loads((HERE/"aggregate.json").read_bytes())
    out, estimates = {}, {}
    for name in ("canonical","projection","direct"):
        factor = 100 if name == "projection" else 1
        passes, orders, rates = [], [], {}
        for key in ("first","second"):
            scores = [factor*F(str(r[key+"_"+name])) for r,_ in cases]
            directions = np.array([sign(scores[i]-scores[j]) for i,j in pairs])
            orders.append(directions)
            passes.append(scores)
            rates[key] = {"exact_floor": scores.count(0), "near_floor":sum(x<=10 for x in scores),
                          "exact_ceiling":scores.count(100), "near_ceiling":sum(x>=90 for x in scores),
                          "ties":int(sum(directions==0)), "distinct":len(set(scores))}
        l,r = orders
        margin = np.where(l == r, l*truth, 0)
        for key, mask in masks.items():
            use = mask & strict
            weights = pair_w[:,use]
            counts = weights.sum(axis=1)
            keep = counts > 0
            values = margin[use]
            sample = (weights @ values)[keep]/counts[keep]
            draws_by_group[key][name] = sample
            strata[key]["methods"][name] = dict(
                right=int(sum(values == 1)), wrong=int(sum(values == -1)),
                reversed=int(sum((l*r < 0) & use)),
                tied_once=int(sum(((l==0) != (r==0)) & use)),
                tied_twice=int(sum((l==0) & (r==0) & use)),
                first=float(.5+.5*(l[use]*truth[use]).mean()),
                second=float(.5+.5*(r[use]*truth[use]).mean()),
                net=float(values.mean()), undefined=int(sum(~keep)),
                ci95=np.percentile(sample,[2.5,97.5]).tolist())
        categories = Counter("both_tied" if x==y==0 else "same_direction" if x==y else
                             "direction_to_tie" if y==0 else "tie_to_direction" if x==0 else "reversed"
                             for x,y in zip(l,r))
        drift = np.array([float(abs(x-y)) for x,y in zip(*passes)])
        prior = observed["methods"][name]
        if (categories != prior["pair_order_changes"] or
                abs(drift.mean()-factor*prior["mean_absolute_change"]) > 1e-10):
            raise ValueError("Saved repeatability differs")
        row = {"passes":rates,"pair_orders":dict(categories),"maximum_drift":float(max(drift))}
        estimates[name] = {}
        def metric(label, values, weights, denom):
            draws = (weights @ values)[denom>0]/denom[denom>0]
            point = float(values.mean())
            row[label] = dict(mean=point, ci95=np.percentile(draws,[2.5,97.5]).tolist(),
                              undefined=len(w)-len(draws))
            estimates[name][label] = point, draws
        metric("absolute_drift",drift,w,w.sum(axis=1))
        metric("same_strict_order",((l==r)&(l!=0)).astype(int),pair_w,totals)
        metric("reversal",(l*r<0).astype(int),pair_w,totals)
        metric("net_stable",margin[strict],pair_w[:,strict],ref_total)
        for label, values in {
            "correct_both":(l==truth)&(r==truth), "wrong_both":(l==-truth)&(r==-truth),
            "first_credit":.5+.5*l*truth, "second_credit":.5+.5*r*truth,
        }.items():
            metric(label,values[strict].astype(float),pair_w[:,strict],ref_total)
        out[name] = row
    differences = {}
    for x,y in combinations(out,2):
        differences[x+"_minus_"+y] = {}
        for k,(point,draws) in estimates[x].items():
            other, paired = estimates[y][k]
            differences[x+"_minus_"+y][k] = dict(point=point-other,
                                                  ci95=np.percentile(draws-paired,[2.5,97.5]).tolist())
    for key, samples in draws_by_group.items():
        methods = strata[key]["methods"]
        strata[key]["net_differences"] = {
            x+"_minus_"+y: dict(point=methods[x]["net"]-methods[y]["net"],
                                ci95=np.percentile(samples[x]-samples[y],[2.5,97.5]).tolist())
            for x,y in combinations(out,2)}
    return dict(stories=12,pairs=len(pairs),strict_reader_pairs=int(strict.sum()),methods=out,strata=strata,
                differences=differences,inputs=PINS,seed=20261223,draws=len(w),numpy=np.__version__)


if __name__ == "__main__":
    root, repeat_root, destination = map(Path,sys.argv[1:])
    files = [repeat_root/"predictions.private.json", repeat_root/"prepared-v1/plan.json",
             root/"predictions-v1.private.json",root/"references-v1.private.json"]
    result = analyze(*(source["load"](file,k) for file,k in zip(files,("repeat","plan","first","reference"))))
    with destination.open("x",encoding="utf8",newline="\n") as f:
        json.dump(result,f,indent=2,sort_keys=True,allow_nan=False)
        f.write("\n")
