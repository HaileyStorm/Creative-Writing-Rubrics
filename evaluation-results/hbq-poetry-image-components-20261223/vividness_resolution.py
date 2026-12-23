"""Retrospective loss from collapsing the same direct 1–7 ratings into two bins."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import image_components as source

LOADER = "f1f2ce7268bfcc9b0131c810b6c1e2417d458b93f9c0826df837d0d1b31d5074"


def analyze(rows):
    n = len(rows)
    pairs = [(i,j) if rows[i]["reader"] > rows[j]["reader"] else (j,i)
             for i,j in combinations(range(n),2) if rows[i]["reader"] != rows[j]["reader"]]
    i, j = np.array(pairs).T
    ratings = [row["direct"] for row in rows]
    if any(x.denominator != 1 or not 1 <= x <= 7 for x in ratings):
        raise ValueError("Expected direct 1-7 judgments")
    levels = np.array(ratings, dtype=int)
    directions = {"direct": np.sign(levels[i]-levels[j])}
    for t in range(2,8):
        binary = (levels >= t).astype(int)
        directions[f"at_least_{t}"] = binary[i] - binary[j]
    for name in ("canonical","words","confidence"):
        values = [r[name] for r in rows]
        if None in values:
            raise ValueError("Incomplete comparator")
        directions[name] = np.array([int(values[a]>values[b])-int(values[a]<values[b]) for a,b in pairs])
    matrix = Counter((int(levels[a]),int(levels[b])) for a,b in pairs)
    rng = np.random.default_rng(20261223)
    mult = rng.multinomial(n,np.full(n,1/n),4000)
    weights = mult[:,i]*mult[:,j]
    totals = weights.sum(axis=1)
    ok = totals>0
    signed = np.stack(list(directions.values()))
    draws = .5+.5*(weights[ok] @ signed.T)/totals[ok,None]
    def interval(values):
        return np.percentile(values,[2.5,97.5]).tolist() if len(values) else None
    report = {}
    for k,(name,s) in enumerate(directions.items()):
        agree, reverse = int(sum(s>0)), int(sum(s<0))
        stats = dict(agree=agree, reverse=reverse, ties=len(pairs)-agree-reverse,
                     credit=float(Fraction(len(pairs)+agree-reverse,2*len(pairs))),
                     direct_minus=float((signed[0]-s).mean()/2),
                     ci95_direct_minus=interval(draws[:,0]-draws[:,k]))
        if name.startswith("at_least"):
            if np.any((s!=0)&(s!=signed[0])):
                raise ValueError("Monotone recoding reversed a pair")
            stats["correct_lost"] = report["direct"]["agree"]-agree
            stats["errors_hidden"] = report["direct"]["reverse"]-reverse
        report[name] = stats
    best = max(report[f"at_least_{t}"]["credit"] for t in range(2,8))
    return dict(poems=n,strict=len(pairs),reader_ties=n*(n-1)//2-len(pairs),
                direct_counts=[int(sum(levels==v)) for v in range(1,8)],
                higher_reader_by_lower_reader=[[matrix[a,b] for b in range(1,8)] for a in range(1,8)],
                methods=report,undefined=int(sum(~ok)),best_binary_credit=best,
                direct_minus_best=report["direct"]["credit"]-best,
                ci95_reselecting_best=interval(draws[:,0]-draws[:,1:7].max(axis=1)))


def main(live, studies, output):
    source.checked(Path(source.__file__),LOADER)
    args = SimpleNamespace(live=live,studies=studies)
    results = {s[0]:analyze(source.panel(args,s)) for s in source.SOURCES}
    with output.open("x", encoding="utf8", newline="\n") as f:
        json.dump(dict(panels=results,loader=LOADER,script=sha256(Path(__file__).read_bytes()).hexdigest(),
                       seed=20261223,draws=4000,numpy=np.__version__), f, sort_keys=True,indent=2,allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
