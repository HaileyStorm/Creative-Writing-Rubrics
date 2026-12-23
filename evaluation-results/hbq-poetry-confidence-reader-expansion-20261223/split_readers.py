"""Use separate reader groups to select and evaluate imagery comparisons."""
from fractions import Fraction
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"hbq-poetry-image-components-20261223"))
from image_components import SOURCES, checked, panel
from verdict_bound import patterns

METHODS = ("canonical", "confidence", "both", "concrete", "direct", "words")
SEED = 20261223
DRAWS = 2000


def summarize(mask, truth, directions, weights):
    matched = mask & (truth != 0)
    counts = matched.sum(axis=1)
    if not counts.all():
        raise ValueError("No held-out decisions")
    result = {"mean_selected": float(mask.sum(axis=1).mean()),
              "mean_test_ties": float((mask & (truth == 0)).sum(axis=1).mean()),
              "mean_scored": float(counts.mean()), "methods": {}}
    pair_weights = matched * weights
    totals = pair_weights.sum(axis=1)
    ok = totals > 0
    result["undefined_resamples"] = int((~ok).sum())
    point, draws = {}, {}
    for key, direction in directions.items():
        credit = .5 + .5 * truth * direction
        point[key] = (credit * matched).sum(axis=1) / counts
        draws[key] = (credit * pair_weights).sum(axis=1)[ok] / totals[ok]
        data = {"credit": float(point[key].mean()),
                "mean_correct": float(((direction == truth) & matched).sum(axis=1).mean()),
                "mean_wrong": float(((direction == -truth) & matched).sum(axis=1).mean()),
                "mean_ties": float(((direction == 0) & matched).sum(axis=1).mean()),
                "sensitivity": np.percentile(draws[key], [2.5, 97.5]).tolist()}
        result["methods"][key] = data
    for key, data in result["methods"].items():
        if key != "direct":
            data["minus_direct"] = float((point[key] - point["direct"]).mean())
            data["difference_sensitivity"] = np.percentile(
                draws[key] - draws["direct"], [2.5, 97.5]).tolist()
    return result


def tied_subsets(states, i, j, strong, truth, directions, weights):
    same = np.array([states[a] == states[b] for a, b in zip(i, j)])
    tied = directions["canonical"] == 0
    if np.any(same & ~tied):
        raise ValueError("Equal verdicts yielded unequal scores")
    different = tied & ~same
    # Check that the direction tested below isolates applicability alone.
    for a, b in zip(i[different], j[different]):
        left, right = dict(states[a]), dict(states[b])
        if left.keys() != right.keys() or len(left) != 6:
            raise ValueError("Question identity differs")
        for key in left:
            expected = {"YES", "NOT_APPLICABLE"} if key.endswith(".figurative") else {"YES"}
            if {left[key], right[key]} != expected:
                raise ValueError("Different contrast among tied patterns")
    yes = np.array([sum(v == "YES" for _, v in pattern) for pattern in states])
    subsets = {}
    for key, subset in (("same", same), ("applicability", different),
                        ("same_and_direct_tied", same & (directions["direct"] == 0))):
        predictors = dict(directions, yes_count=np.sign(yes[i] - yes[j]))
        subsets[key] = dict(summarize(strong & subset, truth, predictors, weights),
                            possible=int(subset.sum()))
    return subsets


def evaluate(rows, ratings, splits, rng, states):
    n = len(rows)
    for row, values in zip(rows, ratings.T, strict=True):
        if Fraction(int(values.sum()), int(np.count_nonzero(values))) != row["reader"]:
            raise ValueError("Reader reconstruction differs")
    i, j = np.triu_indices(n, 1)
    votes = np.sign(ratings[:, i] - ratings[:, j])
    votes[(ratings[:, i] == 0) | (ratings[:, j] == 0)] = 0
    margin = splits @ votes
    support = splits @ abs(votes)
    if support.min() == 0:
        raise ValueError("No screening votes")
    strong = 3 * abs(margin) >= support  # at least 2:1 among strict votes
    truth = np.sign((1 - splits) @ votes)
    directions = {k: np.array([(rows[a][k] > rows[b][k]) - (rows[a][k] < rows[b][k])
                               for a, b in zip(i, j)]) for k in METHODS}
    directions["screen_majority"] = np.sign(margin)
    samples = rng.multinomial(n, np.full(n, 1/n), DRAWS)
    weights = samples[:, i] * samples[:, j]
    return {"poems": n, "pairs": len(i), "min_screen_votes": int(support.min()),
            "strong_ties": tied_subsets(states, i, j, strong, truth, directions, weights),
            "strong": summarize(strong, truth, directions, weights),
            "strong_min_12": summarize(strong & (support >= 12), truth, directions, weights),
            "remaining": summarize(~strong, truth, directions, weights)}


def opened_panels(studies, adapters):
    for name, pin in {
        "freeze.py": "36e84314afddcce330264dd130c1490b46440cf0dcfff93ec5ef424ad1cb733e",
        "project_references.py": "1d369576eb4a250e26651c5b476a5437951396ac284d9b3cdd19bd1568373bf3",
    }.items():
        checked(adapters/name, pin)
    sys.path.insert(0, str(adapters.resolve()))
    from freeze import VIS
    from project_references import BEHAVIORAL, project_selected

    used = set()
    for source in SOURCES[2:]:
        folder, _, n, _, pin, ref, _ = source
        paths = SimpleNamespace(studies=studies, live=VIS)
        rows = panel(paths, source)
        cases = json.loads(checked(studies/folder/"predictions-v1.private.json", pin))["rows"]
        ids = {c["item_id"] for c in cases}
        if len(ids) != n or used & ids:
            raise ValueError("Panel membership differs")
        used.update(ids)
        projected, _, _, _ = project_selected({"cases": cases}, ids)
        ratings = np.array([[p["panels"]["all_behavioral"]["ratings_by_reader"].get(reader, 0)
                             for p in projected] for reader in sorted(BEHAVIORAL)])
        yield source, paths, rows, ratings


def main(studies, adapters):
    rng = np.random.default_rng(SEED)
    splits = np.array([rng.permutation([1]*25 + [0]*26) for _ in range(DRAWS)])
    results = {}
    for source, paths, rows, ratings in opened_panels(studies, adapters):
        folder, _, _, _, pin, ref, _ = source
        results[folder] = dict(evaluate(rows, ratings, splits, rng, list(patterns(paths, source))),
                               predictions_sha256=pin, references_sha256=ref)
    print(json.dumps(dict(seed=SEED, splits=DRAWS, panels=results, numpy=np.__version__),
                     indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
