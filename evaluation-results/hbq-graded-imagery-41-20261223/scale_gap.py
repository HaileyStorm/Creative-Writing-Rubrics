"""Oracle lower bounds on mapped MAE with the observed score multiset fixed."""
import json
from pathlib import Path
import sys

import numpy as np

from combine import REPEAT
from repeat_metrics import DRAWS, SEED, SCALES, interval, matched_inputs


def analyze(study):
    first, second, votes, _ = matched_inputs(
        study/"predictions-v1.private.json", study/"repeat-v1.private.json",
        study/"reader-means-v1.private.json", REPEAT)
    rated = votes.any(axis=1)
    votes = votes[rated]
    n, readers = votes.shape
    if (n, readers) != (40, 51):
        raise ValueError("Unexpected coverage")

    rng = np.random.default_rng(SEED)
    people = np.vstack([np.ones(readers, dtype=int),
                        rng.multinomial(readers, np.full(readers, 1/readers), DRAWS)])
    cases = np.vstack([np.arange(n), rng.integers(n, size=(DRAWS, n))])
    seen = people @ (votes > 0).T
    if not seen.all():
        raise ValueError("Empty reader panel in resample")
    means = (people @ votes.T / seen - 1) / 6
    target = np.take_along_axis(means, cases, axis=1)
    ordered = np.sort(target, axis=1)
    passes = []
    for panel in (first, second):
        metrics = {}
        for key, (lo, hi) in SCALES.items():
            values = np.array([float((row[key]-lo)/(hi-lo)) for row in panel])[rated]
            scores = values[cases]
            error = np.abs(scores-target).mean(axis=1)
            best = np.abs(np.sort(scores, axis=1)-ordered).mean(axis=1)
            bias = (scores-target).mean(axis=1)
            metrics[key] = dict(mae=error, best_mae=best, signed_bias=bias,
                                shape=best-np.abs(bias), assignment=error-best)
        for row in metrics.values():
            row["best_minus_observed_direct"] = row["best_mae"]-metrics["direct"]["mae"]
        passes.append({k: {name: interval(x) for name, x in row.items()}
                       for k, row in metrics.items()})
    return dict(rated=n, readers=readers, seed=SEED, draws=DRAWS, passes=passes)


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1])), indent=2, sort_keys=True, allow_nan=False))
