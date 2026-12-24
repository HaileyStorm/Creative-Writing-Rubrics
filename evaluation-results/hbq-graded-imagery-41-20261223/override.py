"""Exploratory pair decisions: can two strict readings improve on longer-first?"""
import json
import sys

import numpy as np

from repeat_metrics import DRAWS, FIRST, READERS, SCALES, SEED, interval, matched_inputs


def analyze(first, second, votes):
    rng = np.random.default_rng(SEED)

    def draws(n):
        return np.vstack([np.ones(n, dtype=np.int64),
                          rng.multinomial(n, np.full(n, 1/n), DRAWS)])

    readers = draws(votes.shape[1])
    poems = draws(len(first))
    i, j = np.triu_indices(len(first), 1)
    totals, seen = readers @ votes.T, readers @ (votes > 0).T
    sign = np.sign(totals[:, i]*seen[:, j] - totals[:, j]*seen[:, i])
    signed = sign * poems[:, i] * poems[:, j]
    denom = abs(signed).sum(axis=1)
    strict = sign[0] != 0
    rated = votes.any(axis=1)

    def order(panel, key):
        x = [row[key] for row in panel]
        return np.array([(x[a] > x[b]) - (x[a] < x[b]) for a, b in zip(i, j)])

    def credit(direction):
        return .5 + .5 * (signed @ direction) / denom

    def cycles(direction):
        edges = np.zeros((len(first), len(first)), dtype=np.int64)
        edges[i, j] = direction
        graph = ((edges - edges.T) > 0).astype(np.int64)[rated][:, rated]
        return int(np.trace(graph @ graph @ graph) // 3)

    words = order(first, "words")
    baseline = credit(words)
    methods = {}
    for key in SCALES:
        a, b = order(first, key), order(second, key)
        stable = np.where(a*b == 1, a, 0)
        hybrid = np.where(stable != 0, stable, words)
        scores = credit(hybrid)
        # Exact sums preserve ties of the two-pass means.
        mean = order([{key: x[key] + y[key]} for x, y in zip(first, second, strict=True)], key)
        ranked = np.where(mean == 0, words, mean)
        rank_scores = credit(ranked)
        ranking = dict(credit=interval(rank_scores), minus_words=interval(rank_scores - baseline),
                       minus_mean=interval(rank_scores - credit(mean)),
                       minus_hybrid=interval(rank_scores - scores),
                       ties=int((strict & (ranked == 0)).sum()), strict_cycles=cycles(ranked))
        groups = {}
        for name, mask in (("reverse", stable*words < 0),
                           ("break_tie", (words == 0) & (stable != 0))):
            outcome = stable * sign[0]
            groups[name] = dict(right=int((mask & (outcome > 0)).sum()),
                                wrong=int((mask & (outcome < 0)).sum()))
        methods[key] = dict(**groups, ranking=ranking, credit=interval(scores),
                            minus_words=interval(scores - baseline),
                            minus_stable_only=interval(scores - credit(stable)),
                            ties=int((strict & (hybrid == 0)).sum()),
                            strict_cycles=cycles(hybrid))
    return dict(strict=int(strict.sum()), rated=int(rated.sum()), words=interval(baseline),
                methods=methods, seed=SEED, draws=DRAWS)


if __name__ == "__main__":
    data = analyze(*matched_inputs(*sys.argv[1:])[:3])
    data.update(first_sha256=FIRST, repeat_sha256=sys.argv[4], readers_sha256=READERS)
    print(json.dumps(data, indent=2, sort_keys=True, allow_nan=False))
