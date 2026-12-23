"""Evaluate direct vividness with a fixed secondary ordering on tied grades."""
from itertools import combinations
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import image_components as source
from vividness_resolution import LOADER


def evaluate(rows):
    n = len(rows)
    pairs = [(a, b) if rows[a]["reader"] > rows[b]["reader"] else (b, a)
             for a, b in combinations(range(n), 2) if rows[a]["reader"] != rows[b]["reader"]]
    i, j = np.array(pairs).T
    counts = np.random.default_rng(20261223).multinomial(n, np.full(n, 1/n), 4000)
    weights = counts[:, i] * counts[:, j]
    total = weights.sum(axis=1)
    ok = total > 0

    def directions(key):
        return np.array([(rows[a][key] > rows[b][key]) - (rows[a][key] < rows[b][key])
                         for a, b in pairs])

    direct = directions("direct")
    tied = direct == 0
    result = {}
    gains = {}
    for key in ("canonical", "words", "confidence", "both"):
        secondary = directions(key)
        change = np.where(tied, secondary, 0)
        gains[key] = (weights[ok] @ change) / (2 * total[ok])
        result[key] = dict(correct=int(sum(change > 0)), wrong=int(sum(change < 0)),
                           remaining_ties=int(sum(tied & (secondary == 0))),
                           credit=float(.5 + (direct + change).mean()/2),
                           gain=float(change.mean()/2),
                           gain_range=np.percentile(gains[key], [2.5, 97.5]).tolist())
    return dict(poems=n, strict=len(pairs), reader_ties=n*(n-1)//2-len(pairs),
                direct_credit=float(.5 + direct.mean()/2), direct_ties=int(tied.sum()),
                secondary=result, undefined=int(sum(~ok)),
                two_minus_six=result["both"]["gain"]-result["confidence"]["gain"],
                two_minus_six_range=np.percentile(gains["both"]-gains["confidence"], [2.5, 97.5]).tolist())


if __name__ == "__main__":
    source.checked(Path(source.__file__), LOADER)
    paths = SimpleNamespace(live=Path(sys.argv[1]), studies=Path(sys.argv[2]))
    results = {}
    for spec in source.SOURCES:
        rows = source.panel(paths, spec)
        matched = [r for r in rows if r["concrete"] is not None and r["relation"] is not None]
        results[spec[0]] = dict(evaluate(matched), planned=len(rows), predictions=spec[4], references=spec[5])
    print(json.dumps(dict(panels=results, loader=LOADER, draws=4000, seed=20261223),
                     sort_keys=True, indent=2, allow_nan=False))
