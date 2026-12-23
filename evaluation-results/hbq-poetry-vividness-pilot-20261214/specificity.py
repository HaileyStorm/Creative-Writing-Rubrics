"""Cross two exposed reader dimensions against the same saved predictions."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import numpy as np

MANIFEST = "0cbe561afff3862db3f03331c0a9e173c81d0a829e3a12cc1567d109e8b70d58"
FREEZE = "646e829745bd43029c4baa0c2002ae29caf43da53363a3a7b164300e8b551fd8"
READERS = "d29421b2d77f3046522ddd0925de27ffcc5d3675c13bff0fe3358b82e2a2678f"
SEED, DRAWS = 5457, 5000


def checked(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Changed input: " + path.name)
    return raw


def panel(root):
    study = root / "poetry-vividness-pilot-20261214"
    prep = study / "prepared"
    plan = json.loads(checked(prep / "manifest.json", MANIFEST))
    saved = json.loads(checked(study / "analysis-predictions.private.json", FREEZE))
    ref = plan["human_reference_for_later_analysis"]
    data = json.loads(checked(root / ref["path_from_visualization_root"], READERS))
    ids = [c["private_reference_id"] for c in plan["cases"]]
    if (len(set(ids)) != 11 or data["cohort"] != ids or saved["manifest_sha256"] != MANIFEST
            or ref["sha256"] != READERS or data["prediction_completion_sha256"] != plan["prediction_completion_sha256"]):
        raise ValueError("Panel binding differs")
    methods = ("direct", "direct_appeal", "ordinal", "image_domain", "image_confidence", "whole_cwr")
    scores = {k: [] for k in (*methods, "words", "ttr")}
    for case, row in zip(plan["cases"], saved["cases"], strict=True):
        if row["case"] != case["case"]:
            raise ValueError("Prediction order differs")
        for key in methods:
            scores[key].append(F(row["values"][key]))
        p = case["poem"]
        text = checked(prep / p["path"], p["sha256"]).decode("utf-8-sig")
        tokens = re.findall(r"\w+", text.casefold())
        scores["words"].append(len(tokens))
        scores["ttr"].append(F(len(set(tokens)), len(tokens)))
    dimensions = ("Imagery", "AA")
    ratings = np.zeros((2, 51, 11), dtype=int)
    readers = {}
    for d in data["participant_item_decisions"]:
        if d["dimension"] not in dimensions or d["state"] != "valid":
            continue
        j = readers.setdefault(d["participant_id"], len(readers))
        index = dimensions.index(d["dimension"]), j, ids.index(d["item_id"])
        if ratings[index] or d["value"] not in range(1, 8):
            raise ValueError("Unexpected rating")
        ratings[index] = d["value"]
    for d in data["aggregates"]:
        if d["dimension"] in dimensions:
            v = ratings[dimensions.index(d["dimension"]), :, ids.index(d["item_id"])]
            if np.count_nonzero(v) != d["valid_raters"] or abs(v[v>0].mean()-d["mean"]) > 1e-10:
                raise ValueError("Mean differs")
    if len(readers) != 51:
        raise ValueError("Reader panel differs")
    return scores, ratings


def summary(x):
    good = x[1:][np.isfinite(x[1:])]
    return dict(point=float(x[0]) if np.isfinite(x[0]) else None, undefined=DRAWS-len(good),
                ci95=np.percentile(good, [2.5, 97.5]).tolist() if len(good) else None)


def within_reader(ratings, models, i, j):
    # Both axes must be observed and strict for the same reader on the same pair.
    observed = ((ratings[:, :, i] > 0) & (ratings[:, :, j] > 0)).all(axis=0)
    x, y = np.sign(ratings[:, :, i] - ratings[:, :, j])
    usable = observed & (x*y != 0)
    opposite = usable & (x != y)
    counts = opposite.sum(axis=1)
    valid = counts > 0
    result = {}
    for name, z in models.items():
        value = (opposite*(x*z)).sum(axis=1)
        result[name] = dict(pooled=float(.5+.5*value.sum()/counts.sum()),
                            equal_reader=float(.5+.5*(value[valid]/counts[valid]).mean()))
    return dict(possible=observed.size, observed=int(observed.sum()), strict=int(usable.sum()),
                opposite=int(opposite.sum()), contributing=int(valid.sum()), imagery_credit=result)


def analyze(scores, ratings):
    rng = np.random.default_rng(SEED)

    def draws(n):
        return np.vstack((np.ones(n, dtype=int), rng.multinomial(n, np.full(n, 1/n), DRAWS)))

    people, poems = draws(51), draws(11)
    i, j = np.triu_indices(11, 1)
    weights = poems[:, i]*poems[:, j]
    totals = people @ ratings
    counts = people @ (ratings > 0)
    imagery, appeal = np.sign(totals[:, :, i]*counts[:, :, j] - totals[:, :, j]*counts[:, :, i])
    strict = imagery*appeal != 0
    opposite = imagery*appeal < 0
    models = {k: np.array([(x[a]>x[b])-(x[a]<x[b]) for a,b in zip(i,j)]) for k,x in scores.items()}
    methods = {}
    for name, direction in models.items():
        methods[name] = {}
        for dim, target in (("imagery", imagery), ("appeal", appeal)):
            align = target[0]*direction
            methods[name][dim] = [int(((align == k) & strict[0]).sum()) for k in (1, 0, -1)]
    comparisons = {}
    x, y = models["direct"], models["direct_appeal"]
    for key, mask in (("both_strict", strict), ("opposite", opposite), ("same", strict & ~opposite)):
        w = weights*mask
        n = w.sum(axis=1)
        credit = {}
        for dim, target in (("imagery", imagery), ("appeal", appeal)):
            with np.errstate(divide="ignore", invalid="ignore"):
                credit[dim] = {k: .5+.5*((target*w)@z)/n for k,z in models.items()}
        a = credit["imagery"]["direct"] - credit["imagery"]["direct_appeal"]
        b = credit["appeal"]["direct_appeal"] - credit["appeal"]["direct"]
        comparisons[key] = dict(pairs=int(n[0]), imagery_advantage=summary(a),
                                appeal_advantage=summary(b), matched_minus_swapped=summary((a+b)/2),
                                confidence_minus_direct_imagery=summary(
                                    credit["imagery"]["image_confidence"]-credit["imagery"]["direct"]),
                                credits={d:{k:summary(v) for k,v in m.items()} for d,m in credit.items()})
    degree = np.bincount(np.r_[i[opposite[0]], j[opposite[0]]], minlength=11)
    if comparisons["both_strict"]["pairs"] != 55 or methods["direct"]["imagery"] != [29,16,10]:
        raise ValueError("Published comparisons differ")
    return dict(seed=SEED, draws=DRAWS, numpy=np.__version__, ratings=(ratings>0).sum(axis=(1,2)).tolist(),
                both_ratings=int(((ratings[0]>0)&(ratings[1]>0)).sum()),
                opposite_direct_orders=[[int((opposite[0] & (x*imagery[0]==u) & (y*appeal[0]==v)).sum())
                                         for v in (1,0,-1)] for u in (1,0,-1)],
                opposite_max_pairs_per_poem=int(degree.max()),
                within_reader=within_reader(ratings, models, i, j),
                partitions=methods, comparisons=comparisons)


if __name__ == "__main__":
    print(json.dumps(analyze(*panel(Path(sys.argv[1]))), indent=2, sort_keys=True, allow_nan=False))
