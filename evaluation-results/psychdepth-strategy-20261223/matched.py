"""Joint strategy and length restriction on previously opened PsychDepth stories."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

from analyze import load, sign
from facets import attach

METHODS = ("cwr", "effect", "balanced", "pds", "words", "peers")


def measure(groups, cutoff):
    grids, stories, ties = [], set(), Counter()
    pairs = human_ties = same_generator = 0
    for group in groups.values():
        rows = []
        for a, b in combinations(group, 2):
            if a["profile"] != b["profile"]:
                continue
            x, y = a["words"], b["words"]
            if 100*abs(x-y) > cutoff*max(x, y):
                continue
            stories.update((a["case"], b["case"]))
            pairs += 1
            same_generator += a["generator"] == b["generator"]
            gap = [u-v for u, v in zip(a["labels"], b["labels"], strict=True)]
            total = sum(gap)
            fixed = [sign(a[k], b[k]) for k in METHODS[:-1]]
            panel = []
            for g in gap:
                predictions = fixed + [sign(total-g, 0)]
                human_ties += g == 0
                ties.update(k for k, p in zip(METHODS, predictions) if not p)
                panel.append([(1 + sign(g, 0)*p)/2 for p in predictions])
            rows.append(panel)
        if rows:
            grids.append(np.mean(rows, axis=0))
    data = np.array(grids)
    n = len(grids)
    rng = np.random.default_rng(20261223)
    p = rng.integers(n, size=(10000, n, 1))
    r = rng.integers(5, size=(10000, 1, 5))
    samples = data[p, r].mean(axis=(1, 2))
    point = data.mean(axis=(0, 1))
    omit = (n*point - data.mean(axis=1))/(n-1)

    def summary(k, base=None):
        def contrast(arr):
            return arr[..., k] if base is None else arr[..., k] - arr[..., base]
        leave = contrast(omit)
        return dict(point=float(contrast(point)),
                    ci95=np.percentile(contrast(samples), [2.5, 97.5]).tolist(),
                    omit=[float(leave.min()), float(leave.max())])

    return dict(pairs=pairs, premises=n, stories=len(stories), same_generator=same_generator,
                reader_ties=human_ties, slots=5*pairs,
                methods={m:dict(tied_slots=ties[m], credit=summary(k),
                                minus_cwr=summary(k, 0), minus_words=summary(k, 4))
                         for k, m in enumerate(METHODS)})


if __name__ == "__main__":
    root = Path(sys.argv[1])
    groups = load(root)
    attach(root, groups)
    print(json.dumps({str(c): measure(groups, c) for c in (10, 20)},
                     indent=2, sort_keys=True, allow_nan=False))
