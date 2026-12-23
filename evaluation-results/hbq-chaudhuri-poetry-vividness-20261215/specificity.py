"""Recount the frozen two-dimension comparison using the retained study root."""
from collections import Counter
from fractions import Fraction as F
from io import BytesIO
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np

from reader_level_v1 import N, PRED, REF, SOURCE, load

DRAWS, SEED = 5000, 5457


def predictions(root):
    pred = json.loads(load(root / "predictions-v2.private.json", PRED))
    scores = {k: [] for k in ("canonical", "confidence", "direct", "words")}
    for i, row in enumerate(pred["rows"], 1):
        if row["ordinal"] != i:
            raise ValueError("Prediction order differs")
        cwr = row["cwr"]
        path = root / "live-chaudhuri-poetry-v2" / f"case-{i:03d}" / "cwr"
        result = json.loads(load(path / "score.json", cwr["score_sha256"]), parse_float=F)
        questions = result["domains"][0]["questions"]
        if len(questions) != 6 or result["final_score"]["observed"] != F(str(cwr["canonical"])):
            raise ValueError("Score differs")
        total = mass = F()
        for q in questions:
            if q["verdict"] in ("CANNOT_ASSESS", "NOT_APPLICABLE"):
                continue
            w, c = q["weight"], q["confidence"]
            if q["verdict"] not in ("YES", "NO") or w <= 0 or not 0 <= c <= 1:
                raise ValueError("Invalid leaf")
            mass += w * (c if q["verdict"] == "YES" else 1-c)
            total += w
        scores["confidence"].append(mass/total)
        scores["canonical"].append(F(str(cwr["canonical"])))
        scores["direct"].append(row["direct"])
        scores["words"].append(row["words"])
    if len(pred["rows"]) != 25 or pred["replayed_native_receipts"] != 50:
        raise ValueError("Prediction coverage differs")
    return scores


def ratings(root):
    rows = []
    with ZipFile(BytesIO(load(root / "DATASET.xlsx", SOURCE))) as z, z.open("xl/worksheets/sheet1.xml") as f:
        for _, row in ET.iterparse(f):
            if row.tag != N+"row" or row.get("r") == "1":
                continue
            cells = {}
            for cell in row.findall(N+"c"):
                k = cell.get("r").rstrip("0123456789")
                if k in ("A", "B", "H", "D") and cell.get("t") in (None, "n"):
                    cells[k] = cell.findtext(N+"v")
            rows.append((cells["A"], int(cells["B"]), cells.get("H"), cells.get("D")))
            row.clear()
    keys = Counter((p, q) for p, q, *_ in rows)
    people = sorted({p for p, _ in keys})
    if (len(rows), len(keys), len(people), set(q for _, q in keys)) != (2400, 2398, 96, set(range(1, 26))):
        raise ValueError("Source dimensions differ")
    v = np.zeros((2, 96, 25), dtype=int)
    for p, q, *values in rows:
        if keys[p, q] != 1:
            continue
        for axis, raw in enumerate(values):
            try:
                x = F(raw)
            except (ValueError, TypeError, ZeroDivisionError):
                continue
            if x.denominator == 1 and 1 <= x <= 7:
                v[axis, people.index(p), q-1] = int(x)
    ref = json.loads(load(root / "reference-v1.private.json", REF))
    if ref["prediction_sha256"] != PRED or sum(n for n in keys.values() if n>1) != 4:
        raise ValueError("Reference or exclusions differ")
    for q, r in enumerate(ref["rows"]):
        a = v[0, :, q]
        if r["ordinal"] != q+1 or F(int(a.sum()), np.count_nonzero(a)) != F(r["vividness_mean"]):
            raise ValueError("Vividness mean differs")
    return v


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

    people, poems = draws(96), draws(25)
    i, j = np.triu_indices(25, 1)
    weights = poems[:, i]*poems[:, j]
    totals = people @ ratings
    counts = people @ (ratings > 0)
    imagery, appeal = np.sign(totals[:, :, i]*counts[:, :, j] - totals[:, :, j]*counts[:, :, i])
    eligible = (counts >= 80).all(axis=0)
    available = eligible[:, i] & eligible[:, j]
    strict = available & (imagery*appeal != 0)
    opposite = strict & (imagery*appeal < 0)
    models = {k: np.array([(x[a]>x[b])-(x[a]<x[b]) for a,b in zip(i,j)]) for k,x in scores.items()}
    methods = {}
    for name, direction in models.items():
        methods[name] = {}
        for dim, target in (("imagery", imagery), ("appeal", appeal)):
            align = target[0]*direction
            methods[name][dim] = [int(((align == k) & strict[0]).sum()) for k in (1, 0, -1)]

    for name, expected in (("canonical", [61,150,88]), ("direct",[192,60,47]), ("words",[210,5,84])):
        observed = imagery[0]*models[name]
        if [int(((observed == k) & (imagery[0]!=0)).sum()) for k in (1,0,-1)] != expected:
            raise ValueError("Vividness partitions differ")
    comparisons, gaps = {}, {}
    for name, mask in (("all", strict), ("opposite", opposite), ("same", strict & ~opposite)):
        w = weights*mask
        denom = w.sum(axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            credits = {k: .5+.5*((w*imagery)@z)/denom for k,z in models.items()}
        gaps[name] = credits["confidence"] - credits["direct"]
        comparisons[name] = dict(pairs=int(denom[0]), confidence_minus_direct=summary(gaps[name]),
                                 imagery={k:summary(x) for k,x in credits.items()})
    counts0 = counts[:,0]
    withheld = 300-int(available[0].sum())
    replicate = (min(comparisons[k]["pairs"] for k in ("same","opposite")) >= 10
                 and gaps["opposite"][0] > 0 > gaps["same"][0])
    return dict(seed=SEED, draws=DRAWS, numpy=np.__version__, directional_replication=bool(replicate),
                ratings=counts0.sum(axis=1).tolist(), invalid_singletons=(2396-counts0.sum(axis=1)).tolist(),
                eligible_poems=int(eligible[0].sum()), missing_pairs=withheld,
                tied_either=300-withheld-int(strict[0].sum()),
                opposite_max_per_poem=int(np.bincount(np.r_[i[opposite[0]],j[opposite[0]]], minlength=25).max()),
                partitions=methods, comparisons=comparisons, within_reader=within_reader(ratings, models, i, j),
                difference_of_gaps=summary(gaps["opposite"]-gaps["same"]))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    print(json.dumps(analyze(predictions(root), ratings(root)), indent=2, sort_keys=True, allow_nan=False))
