"""Compare repeated agreement to one reading at equal strict-pair coverage."""
import json
import sys

import numpy as np

from repeat_metrics import DRAWS, FIRST, READERS, SCALES, SEED, interval, matched_inputs


def gap_control(gaps, truth, weight, budget):
    # Sort exact rational gaps. Keep a uniform fraction of the boundary group.
    levels = sorted({abs(g) for g in gaps if g}, reverse=True)
    ranks = {g: i for i, g in enumerate(levels)}
    take = [i for i, g in enumerate(gaps) if g]
    idx = [ranks[abs(gaps[i])] for i in take]
    sign = np.array([1 if gaps[i] > 0 else -1 for i in take])
    wins = []
    for t, w, limit in zip(truth[:, take], weight[:, take], budget, strict=True):
        mass = np.bincount(idx, weights=w, minlength=len(levels))
        right = np.bincount(idx, weights=w * (t == sign), minlength=len(levels))
        if mass.sum() < limit:
            wins.append(np.nan)
            continue
        used = np.clip(limit - (mass.cumsum() - mass), 0, mass)
        wins.append((right * used / np.maximum(mass, 1)).sum())
    return np.array(wins)


def analyze(first, second, votes):
    rng = np.random.default_rng(SEED)

    def draws(n):
        return np.vstack([np.ones(n, dtype=int), rng.multinomial(n, np.full(n, 1/n), DRAWS)])

    readers, poems = draws(votes.shape[1]), draws(len(first))
    totals, seen = readers @ votes.T, readers @ (votes > 0).T
    i, j = np.triu_indices(len(first), 1)
    truth = np.sign(totals[:, i]*seen[:, j] - totals[:, j]*seen[:, i])
    weight = poems[:, i]*poems[:, j]*(truth != 0)
    results = {}
    direct = [first[x]["direct"] - first[y]["direct"] for x,y in zip(i,j)]
    for key in SCALES:
        a, b = [[p[x][key] - p[y][key] for x,y in zip(i,j)] for p in (first,second)]
        stable = np.array([int(x > 0) - int(x < 0) if x*y > 0 else 0 for x,y in zip(a,b)])
        shown = weight @ abs(stable)
        right = (weight * (truth == stable)).sum(axis=1)
        control = gap_control(a, truth, weight, shown)
        if not np.isfinite(control).all():
            raise ValueError("First pass cannot cover its own repeated orders")
        with np.errstate(invalid="ignore"):
            results[key] = dict(shown=int(shown[0]), right=int(right[0]),
                                expected_right=float(control[0]), agreement=interval(right/shown),
                                first_gap=interval(control/shown), gain=interval((right-control)/shown))
            if key == "graded":
                single = gap_control(direct, truth, weight, shown)
                results[key].update(direct_gap=interval(single/shown),
                                    gain_over_direct=interval((right-single)/shown))
    return dict(strict=int(weight[0].sum()), methods=results, seed=SEED, draws=DRAWS)


if __name__ == "__main__":
    result = analyze(*matched_inputs(*sys.argv[1:])[:3])
    result.update(first_sha256=FIRST, repeat_sha256=sys.argv[4], readers_sha256=READERS)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
