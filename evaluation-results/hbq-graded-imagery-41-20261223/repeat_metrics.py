"""Paired imagery analyses on complete frozen projections, not native admission."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

FIRST = "6abc45d89e6d8dc1cfbc3832422b88265c49ddae1ef36209012f950750b6d46d"
READERS = "d236c1d292ecefc6650c148df7616305f1c22a3df22dab2cc9e3206b00080b7f"
PLAN = "2c7d4cc3a88a60fbc6af2f1d2d1be43b1cb12f70072b0fde81fa49ea6bf49820"
SCALES = {"graded": (0, 4), "cwr": (0, 100), "direct": (1, 7), "confidence": (0, 1)}
SEED = 20261224
DRAWS = 4000


def load(path, pin):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Projection commitment differs")
    return json.loads(raw)


def values(row):
    return {k: F(str(row[k]["score"])) for k in ("graded", "cwr", "direct")} | {
        "confidence": F(row["cwr"]["confidence_exact"]), "words": F(row["words"])}


def support(x, lo, hi):
    if not all(lo <= t <= hi for t in x):
        raise ValueError("Out of scale")
    return dict(distinct=len(set(x)), floor=x.count(lo), ceiling=x.count(hi),
                near_floor=sum(10*(t-lo) <= hi-lo for t in x),
                near_ceiling=sum(10*(hi-t) <= hi-lo for t in x))


def interval(x):
    valid = x[1:][np.isfinite(x[1:])]
    return dict(point=float(x[0]), undefined=DRAWS-len(valid),
                ci95=np.percentile(valid, [2.5, 97.5]).tolist() if len(valid) else None)


def measure(first, second, votes, *, scales=SCALES, baseline="graded"):
    n = len(first)
    rng = np.random.default_rng(SEED)

    def draws(size):
        return np.vstack([np.ones(size, dtype=np.int64),
                          rng.multinomial(size, np.full(size, 1/size), DRAWS)])

    readers, poems = draws(votes.shape[1]), draws(n)
    totals = readers @ votes.T
    seen = readers @ (votes > 0).T
    i,j = np.triu_indices(n, 1)
    weight = poems[:,i]*poems[:,j]
    truth = np.sign(totals[:,i]*seen[:,j] - totals[:,j]*seen[:,i])
    signed = truth*weight
    denom = abs(signed).sum(axis=1)
    strict = truth[0] != 0
    results, estimates = {}, {}

    def direction(x):
        return np.array([(x[a]>x[b]) - (x[a]<x[b]) for a,b in zip(i,j)])

    def count(mask):
        return int(mask.sum())

    for key in (*scales, "words"):
        x,y = [[row[key] for row in panel] for panel in (first,second)]
        a,b = direction(x),direction(y)
        if key == "words":
            with np.errstate(invalid="ignore", divide="ignore"):
                rates = .5+.5*(signed @ a)/denom
            estimates[key] = {"first":rates, "second":rates}
            results[key] = dict(credit=interval(rates), ties_on_strict=count((a==0)&strict))
            continue
        stable = a*b == 1
        ranks = dict(stable_strict=count(stable), reversed=count(a*b == -1),
                     tied_twice=count((a==0)&(b==0)), tie_broken=count((a==0)&(b!=0)),
                     became_tied=count((a!=0)&(b==0)))
        if sum(ranks.values()) != len(i):
            raise ValueError("Incomplete rank partition")
        shared = np.where(stable,a,0)
        with np.errstate(invalid="ignore", divide="ignore"):
            metrics = dict(first=.5+.5*(signed @ a)/denom, second=.5+.5*(signed @ b)/denom,
                           net_stable=(signed @ shared)/denom)
        data = dict(correct_twice=count(shared*truth[0] == 1),
                    wrong_twice=count(shared*truth[0] == -1),
                    ties_on_strict=[count((z==0)&strict) for z in (a,b)])
        lo,hi = scales[key]
        delta = [float(abs(l-r)) for l,r in zip(x,y)]
        metrics["drift_pct"] = (poems @ np.array(delta))*100/(n*(hi-lo))
        with np.errstate(invalid="ignore", divide="ignore"):
            metrics["stable_fraction"] = (weight @ stable) / weight.sum(axis=1)
        data.update(ranks=ranks, unchanged=delta.count(0), max_drift=max(delta),
                    mean_drift=sum(delta)/n, endpoints=[support(z,lo,hi) for z in (x,y)])
        estimates[key] = metrics
        results[key] = dict(data, estimates={k:interval(v) for k,v in metrics.items()})
    gaps = {k:{m:interval(estimates[baseline][m]-v) for m,v in row.items()}
            for k,row in estimates.items() if k != baseline}
    return dict(poems=n, unlabelled=count(seen[0]==0), pairs=len(i), strict=count(strict),
                methods=results, draws=DRAWS, seed=SEED, **{baseline+"_minus":gaps})


def matched_inputs(original, repeat, reference, repeat_pin):
    a,b,r = load(original, FIRST),load(repeat, repeat_pin),load(reference, READERS)
    if (repeat_pin == FIRST or r["predictions_sha256"] != FIRST or r["plan_sha256"] != PLAN
            or any(p["plan_sha256"] != PLAN or p["original_state"] != "completed"
                   or p["allocated_arms"] != 123 or p["replayed_native_receipts"] != 123
                   or len(p["rows"]) != 41 for p in (a,b))):
        raise ValueError("Expected two complete projections and original references")
    ids, votes, transitions = set(), [], Counter()
    for x,y,z in zip(a["rows"], b["rows"], r["case_means"], strict=True):
        if (not all(x[k]==y[k]==z[k] for k in ("ordinal","item_id","story_sha256","case_id"))
                or x["words"] != y["words"] or x["item_id"] in ids):
            raise ValueError("Unmatched poems")
        ids.add(x["item_id"])
        panel = z["panels"]["all_behavioral"]
        ratings = panel["ratings_by_reader"]
        row = [ratings.get(f"P{i}",0) for i in range(101,152)]
        if (len(ratings) != sum(v!=0 for v in row)
                or ratings and F(sum(row),len(ratings)) != F(panel["mean_exact"])):
            raise ValueError("Reader membership differs")
        votes.append(row)
        s,t = x["cwr"]["states"],y["cwr"]["states"]
        if s.keys()!=t.keys() or len(s)!=6:
            raise ValueError("Leaf membership differs")
        transitions.update(s[k]+"->"+t[k] for k in s)
    first, second = [[values(x) for x in p["rows"]] for p in (a,b)]
    return first, second, np.array(votes), transitions


def main(original, repeat, reference, repeat_pin):
    first, second, votes, transitions = matched_inputs(original, repeat, reference, repeat_pin)
    out = measure(first, second, votes)
    if out["strict"]!=779 or out["unlabelled"]!=1:
        raise ValueError("Unexpected reference coverage")
    out.update(first_sha256=FIRST, repeat_sha256=repeat_pin, readers_sha256=READERS,
               leaf_transitions=transitions)
    print(json.dumps(out, sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main(*sys.argv[1:])
