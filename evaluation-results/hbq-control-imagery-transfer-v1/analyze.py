"""Matched imagery screen. Input arrays come from verified private projections."""
import numpy as np

DRAWS = 4000
SEED = 20261226
LIMITS = {"resolution": (0, 4), "function": (0, 4), "graded": (0, 4), "direct": (1, 7)}


def interval(x):
    valid = x[1:][np.isfinite(x[1:])]
    return dict(point=float(x[0]) if np.isfinite(x[0]) else None,
                undefined=DRAWS-len(valid),
                ci95=np.percentile(valid, [2.5, 97.5]).tolist() if len(valid) else None)


def analyze(votes, blocks, passes, sensory):
    """Rows are texts; vote columns are readers, 0 missing. Sensory is exact."""
    votes = np.asarray(votes)
    if (votes.shape != (27, 51) or votes.dtype.kind not in "iu"
            or not ((votes >= 0) & (votes <= 7)).all()):
        raise ValueError("expected 27 by 51 integer ratings")
    votes = votes.astype(np.int64)
    if (len(blocks) != 27 or any(type(b) is not int or not 1 <= b <= 7 for b in blocks)
            or len(sensory) != 27 or any(x is None for x in sensory) or len(passes) != 2):
        raise ValueError("incomplete panel")
    for p in passes:
        if set(p) != set(LIMITS):
            raise ValueError("wrong predictors")
        for key, (lo, hi) in LIMITS.items():
            if len(p[key]) != 27 or not all(type(v) is int and lo <= v <= hi for v in p[key]):
                raise ValueError(key)
    rng = np.random.default_rng(SEED)

    def draws(n):
        return np.vstack([np.ones(n, dtype=int), rng.multinomial(n, np.full(n, 1/n), DRAWS)])

    rw, tw = draws(51), draws(27)
    i, j = np.triu_indices(27, 1)
    common = (votes[i] > 0) & (votes[j] > 0)
    diff = rw @ ((votes[i]-votes[j])*common).T
    total, count = rw @ votes.T, rw @ (votes > 0).T
    separate = total[:, i]*count[:, j] - total[:, j]*count[:, i]
    weights = tw[:, i]*tw[:, j]
    overlap = common.any(axis=1)
    sizes = count[0]
    means = np.divide(total[0], sizes, out=np.zeros(27), where=sizes > 0)
    out = dict(valid_per_item=sorted(map(int, sizes)), missing=int((votes == 0).sum()),
               no_overlap=int((~overlap).sum()), reader_ties=int(((diff[0] == 0) & overlap).sum()),
               scores={}, panels={})

    def direction(values):
        return np.array([int(values[a] > values[b])-int(values[a] < values[b]) for a, b in zip(i, j)])

    orders = {"words": [np.zeros(len(i), dtype=int)], "sensory": [direction(sensory)]}
    for key, (lo, hi) in LIMITS.items():
        x, y = [np.array(p[key]) for p in passes]
        orders[key] = [direction(x), direction(y)]
        out["scores"][key] = dict(
            changed=int((x != y).sum()), mean_abs_drift=float(abs(x-y).mean()),
            passes=[dict(floor=int((z == lo).sum()), ceiling=int((z == hi).sum()),
                         distinct=len(set(z)), mae=float(abs((z-lo)/(hi-lo)-(means-1)/6)[sizes > 0].mean())
                         if sizes.any() and key != "function" else None) for z in (x, y)])

    for label, target in (("shared", diff), ("separate", separate),
                          ("same_block", diff*(np.asarray(blocks)[i] == np.asarray(blocks)[j]))):
        signed = np.sign(target)*weights
        denom = abs(signed).sum(axis=1)
        strict = target[0] != 0
        panel = dict(strict=int(strict.sum()), methods={}, differences={})
        out["panels"][label] = panel
        estimates = {}

        def net(z):
            return np.divide(signed @ z, denom, out=np.full(len(denom), np.nan), where=denom > 0)

        for key, readings in orders.items():
            rates = [.5 + .5*net(z) for z in readings]
            report = dict(credit=[interval(x) for x in rates],
                          ties=[int(((z == 0) & strict).sum()) for z in readings])
            if len(readings) == 2:
                x, y = readings
                stable = np.where(x == y, x, 0)
                rates.append(net(stable))
                masks = dict(correct_twice=stable*signed[0] > 0, wrong_twice=stable*signed[0] < 0,
                             flips=x*y < 0, tied_twice=(x == 0) & (y == 0),
                             tie_broken=(x == 0) & (y != 0), became_tied=(x != 0) & (y == 0))
                report.update(net_stable=interval(rates[-1]),
                              counts={k: int((m & strict).sum()) for k, m in masks.items()})
            panel["methods"][key] = report
            estimates[key] = rates
        for key, rates in estimates.items():
            if key != "resolution":
                comparisons = rates if len(rates) == 3 else rates * 2
                panel["differences"][key] = {
                    name: interval(x-y) for name, x, y in zip(
                        ("first", "repeat", "net_stable"), estimates["resolution"], comparisons)}
        if label == "shared":
            primary = estimates
            a, b = orders["resolution"]
            panel["on_graded_ties"] = []
            for t, z in enumerate((a, b)):
                selected = strict & (orders["graded"][t] == 0)
                panel["on_graded_ties"].append(dict(
                    right=int((selected & (z*signed[0] > 0)).sum()),
                    wrong=int((selected & (z*signed[0] < 0)).sum()),
                    tied=int((selected & (z == 0)).sum()),
                    flipped=int((selected & (a*b < 0)).sum())))
    if min(sizes) < 40 or out["panels"]["shared"]["strict"] < 300:
        out["decision"] = "inconclusive"
    else:
        res, graded, direct = (primary[k] for k in ("resolution", "graded", "direct"))
        passed = all(res[t][0] - graded[t][0] >= .05 - 1e-12 and res[t][0] > .5
                     and res[t][0] >= max(primary["sensory"][0][0], direct[t][0]) for t in (0, 1))
        passed &= res[2][0] > graded[2][0] and res[2][0] >= direct[2][0]
        out["decision"] = "advance for testing" if passed else "fail"
    return out
