"""Do the same readers favor the same imagery measure on disjoint poems?"""
import json
from pathlib import Path
import sys
import numpy as np

from split_readers import opened_panels

SEED = 20261223
DRAWS = 4000


def contrasts(rows, ratings, rng):
    n = len(rows)
    i, j = np.triu_indices(n, 1)
    truth = np.sign(ratings[:, i] - ratings[:, j])
    truth[(ratings[:, i] == 0) | (ratings[:, j] == 0)] = 0

    def order(key):
        return np.array([(rows[a][key] > rows[b][key]) - (rows[a][key] < rows[b][key])
                         for a, b in zip(i, j)])

    # Keep exact score differences in half-credit units until division.
    advantage = truth * (order("confidence") - order("direct"))
    samples = rng.multinomial(n, np.full(n, 1/n), DRAWS)
    weights = np.vstack([np.ones(n, dtype=int), samples])
    pair = weights[:, i] * weights[:, j]
    denom = pair @ abs(truth).T
    with np.errstate(invalid="ignore"):
        return (pair @ advantage.T) / (2 * denom), int(np.count_nonzero(truth))


def summarize(first, second, weights):
    # Contrast mean second-panel gaps for first-panel winners, excluding ties.
    means = []
    for group in (first > 0, first < 0):
        w = weights * group
        with np.errstate(invalid="ignore"):
            means.append((w * second).sum(axis=1) / w.sum(axis=1))
    difference = means[0] - means[1]
    draws = difference[1:][np.isfinite(difference[1:])]
    return dict(after_confidence=float(means[0][0]), after_direct=float(means[1][0]),
                difference=float(difference[0]), undefined=DRAWS-len(draws),
                interval=np.percentile(draws, [2.5, 97.5]).tolist())


def main(studies, adapters):
    reference = json.loads(Path(__file__).with_name("individual-v2.json").read_bytes())
    rng = np.random.default_rng(SEED)
    panels = {}
    values = []
    for key, (source, _, rows, ratings) in zip(
            ("sensory_27", "expansion_28"), opened_panels(studies, adapters), strict=True):
        delta, strict = contrasts(rows, ratings, rng)
        prior = reference["panels"][key]
        signs = [int((np.sign(delta[0]) == k).sum()) for k in (1, 0, -1)]
        if (strict != prior["strict"] or signs != prior["confidence_vs_direct_reader_wins_ties_losses"]
                or abs(delta[0].mean() - prior["confidence_minus"]["direct"]["point"]) > 1e-12):
            raise ValueError("Does not reproduce the published reader comparison")
        panels[key] = dict(predictions_sha256=source[4], references_sha256=source[5],
                           strict=strict, readers=signs)
        values.append(delta)
    a, b = values
    weights = np.vstack([np.ones(51, dtype=int), rng.multinomial(51, np.full(51, 1/51), DRAWS)])
    counts = [[int(((np.sign(a[0]) == x) & (np.sign(b[0]) == y)).sum())
               for y in (1, 0, -1)] for x in (1, 0, -1)]
    print(json.dumps(dict(panels=panels, seed=SEED, draws=DRAWS, numpy=np.__version__,
                          order=["confidence", "tie", "direct"], first_by_second=counts,
                          crossed=summarize(a, b, weights),
                          fixed_poems=summarize(a[:1], b[:1], weights)),
                     indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
