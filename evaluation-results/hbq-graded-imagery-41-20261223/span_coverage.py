"""Do stable distinctions in the cited passages track reader imagery ratings?"""
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import sys

import numpy as np

from combine import REPEAT
from evidence_repeat import QUESTIONS, WORD, checked, selections
from repeat_metrics import FIRST, DRAWS, SCALES, SEED, interval, load, matched_inputs


def measure(rows, votes, methods):
    n = len(rows)
    i, j = np.triu_indices(n, 1)
    rng = np.random.default_rng(SEED)

    def draws(size):
        return np.vstack([np.ones(size, dtype=np.int64),
                          rng.multinomial(size, np.full(size, 1/size), DRAWS)])

    readers = draws(votes.shape[1])
    poems = draws(n)
    totals, seen = readers @ votes.T, readers @ (votes > 0).T
    truth = np.sign(totals[:, i]*seen[:, j] - totals[:, j]*seen[:, i])
    signed = truth * poems[:, i] * poems[:, j]
    denom = abs(signed).sum(axis=1)
    strict = truth[0] != 0

    def order(key, p):
        x = [row[p][key] for row in rows]
        return np.array([(x[a] > x[b]) - (x[a] < x[b]) for a,b in zip(i,j)])

    def credit(direction):
        return .5 + .5*(signed @ direction)/denom

    results, net = {}, {}
    for key in methods:
        a, b = order(key, 0), order(key, 1)
        stable = np.where(a == b, a, 0)
        net[key] = (signed @ stable)/denom
        outcome = stable * truth[0]
        result = dict(credit=[interval(credit(x)) for x in (a,b)], net=interval(net[key]),
                      right=int((outcome > 0).sum()), wrong=int((outcome < 0).sum()),
                      flips=int((strict & (a*b < 0)).sum()),
                      tied_once=int((strict & ((a == 0) != (b == 0))).sum()),
                      tied_twice=int((strict & (a == 0) & (b == 0)).sum()))
        x, y = [[r[p][key] for r in rows] for p in (0,1)]
        delta = np.array([float(abs(u-v)) for u,v in zip(x,y)])
        result["drift_raw"] = interval((poems @ delta)/n)
        if key != "count":  # Token counts have no common upper endpoint.
            lo, hi = SCALES.get(key, (0, 1))
            result.update(floor=[z.count(lo) for z in (x,y)], ceiling=[z.count(hi) for z in (x,y)],
                          drift=float(sum(abs(u-v) for u,v in zip(x,y))/n),
                          scale_range=hi-lo)
        results[key] = result
    return dict(rated=n, strict=int(strict.sum()), words=interval(credit(order("words",0))),
                methods=results, minus_direct={k:interval(v-net["direct"]) for k,v in net.items()
                                              if k != "direct"})


def analyze(study, original, repeat):
    paths = [study/name for name in ("predictions-v1.private.json", "repeat-v1.private.json")]
    first, second, votes, _ = matched_inputs(*paths, study/"reader-means-v1.private.json", REPEAT)
    rows = []
    counts = {k:Counter() for k in (*QUESTIONS, "graded")}
    for panel, live, path, pin in zip((first,second), (original,repeat), paths, (FIRST,REPEAT)):
        for item, row in zip(load(path,pin)["rows"], panel, strict=True):
            text = checked(study/"prepared-v1"/item["case_id"]/"story.txt",
                           item["story_sha256"]).decode().rstrip()
            selected = selections(item, live, text, counts)
            a,b = [selected[k][1] for k in QUESTIONS]
            if a or b:
                row["count"] = len(a | b)
                row["share"] = F(len(a | b), len(WORD.findall(text)))
            if a and b:
                row["distinct"] = F(len(a ^ b), len(a | b))
    rows = list(zip(first, second, strict=True))
    output = {}
    for key in ("share", "distinct"):
        keep = [k for k,r in enumerate(rows) if all(key in x for x in r)]
        rated = [k for k in keep if votes[k].any()]
        methods = ["direct", "cwr", "graded", "count", "share"]
        if key == "distinct":
            methods.append(key)
        output[key] = dict(paired=len(keep), **measure([rows[k] for k in rated], votes[rated], methods))
    return dict(groups=output, draws=DRAWS, seed=SEED)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path, sys.argv[1:])), sort_keys=True, indent=2, allow_nan=False))
