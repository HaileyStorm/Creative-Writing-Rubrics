"""Exploratory, equal-call imagery comparison on verified projections."""
import json
import sys

import numpy as np

from repeat_metrics import FIRST, READERS, DRAWS, SEED, interval, load

REPEAT = "00cf04559aae67e37b86de10e4f2718d23eeb1769837a6d1f054bca22b90fbb9"


def analyze(original, repeat, readers):
    a, b = load(original, FIRST)["rows"], load(repeat, REPEAT)["rows"]
    ref = load(readers, READERS)["case_means"]
    votes = []
    for x, y, z in zip(a, b, ref, strict=True):
        if not x["item_id"] == y["item_id"] == z["item_id"]:
            raise ValueError("Poem mismatch")
        panel = z["panels"]["all_behavioral"]["ratings_by_reader"]
        votes.append([panel.get(f"P{k}", 0) for k in range(101, 152)])
    votes = np.array(votes)
    n, r = votes.shape
    rng = np.random.default_rng(SEED)

    def sample(size):
        return np.vstack((np.ones(size, dtype=int),
                          rng.multinomial(size, np.full(size, 1/size), DRAWS)))

    people, poems = sample(r), sample(n)
    totals = people @ votes.T
    seen = people @ (votes > 0).T
    i, j = np.triu_indices(n, 1)
    truth = np.sign(totals[:, i]*seen[:, j] - totals[:, j]*seen[:, i])
    signed = truth * poems[:, i] * poems[:, j]
    denom = abs(signed).sum(axis=1)
    if (n, r, denom[0]) != (41, 51, 779):
        raise ValueError("Reference coverage differs")
    observed = poems * (seen > 0)
    target = (totals / np.maximum(seen, 1) - 1) / 6

    # Twelfths for a single rating, twenty-fourths for a two-rating mean.
    d, g = (np.array([[row[key]["score"] for row in panel] for panel in (a, b)])
            for key in ("direct", "graded"))
    d, g = (d - 1)*2, g*3
    methods = {"direct": 2*d, "mixed": d+g, "two_direct": [d.sum(axis=0)],
               "two_graded": [g.sum(axis=0)]}
    out, draws = {}, {}
    for name, runs in methods.items():
        directions, credits, errors, passes = [], [], [], []
        for scores in runs:
            order = np.sign(scores[i] - scores[j])
            directions.append(order)
            comparison = order * truth[0]
            credits.append(.5 + .5*(signed @ order)/denom)
            errors.append((abs(target - scores/24)*observed).sum(axis=1)/observed.sum(axis=1))
            passes.append(dict(correct=int((comparison > 0).sum()),
                               wrong=int((comparison < 0).sum()),
                               tied=int(((truth[0] != 0) & (order == 0)).sum()),
                               floor=int((scores == 0).sum()), ceiling=int((scores == 24).sum()),
                               near_floor=int((scores <= 2.4).sum()),
                               near_ceiling=int((scores >= 21.6).sum()),
                               credit=interval(credits[-1]), mae=interval(errors[-1])))
        stats = dict(credit=np.mean(credits, axis=0), mae=np.mean(errors, axis=0))
        result = dict(passes=passes)
        if len(runs) == 2:
            u, v = directions
            stable = u*v > 0
            both = stable*u*truth[0]
            stats["net_stable"] = (signed @ (stable*u))/denom
            stats["drift_pct"] = (poems @ abs(runs[0]-runs[1]))*100/(24*n)
            result.update(same=int(stable.sum()), reversed=int((u*v < 0).sum()),
                          tied_twice=int(((u == 0) & (v == 0)).sum()),
                          became_tied=int(((u != 0) & (v == 0)).sum()),
                          tie_broken=int(((u == 0) & (v != 0)).sum()),
                          right_twice=int((both > 0).sum()), wrong_twice=int((both < 0).sum()))
        draws[name] = stats
        out[name] = dict(result, estimates={k: interval(v) for k, v in stats.items()})
    gaps = {name: {k: interval(draws["mixed"][k]-v) for k, v in stats.items()}
            for name, stats in draws.items() if name != "mixed"}
    return dict(methods=out, mixed_minus=gaps, draws=DRAWS, seed=SEED)


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]), sort_keys=True, indent=2, allow_nan=False))
