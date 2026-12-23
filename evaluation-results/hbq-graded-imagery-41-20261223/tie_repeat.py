"""Repeatability of new imagery rankings inside the first canonical ties."""
import json
import sys

import numpy as np

from combine import REPEAT
from repeat_metrics import DRAWS, FIRST, READERS, SEED, interval, load, values


def analyze(original, repeat, readers):
    a, b = load(original, FIRST)["rows"], load(repeat, REPEAT)["rows"]
    ref = load(readers, READERS)["case_means"]
    votes = []
    for x, y, z in zip(a, b, ref, strict=True):
        if not x["item_id"] == y["item_id"] == z["item_id"] or x["words"] != y["words"]:
            raise ValueError("Poem mismatch")
        panel = z["panels"]["all_behavioral"]["ratings_by_reader"]
        votes.append([panel.get(f"P{k}", 0) for k in range(101, 152)])
    votes = np.array(votes)
    n, r = votes.shape
    rng = np.random.default_rng(SEED)

    def draw(size):
        return np.vstack((np.ones(size, dtype=int),
                          rng.multinomial(size, np.full(size, 1/size), DRAWS)))

    people, poems = draw(r), draw(n)
    totals = people @ votes.T
    seen = people @ (votes > 0).T
    i, j = np.triu_indices(n, 1)
    truth = np.sign(totals[:, i]*seen[:, j] - totals[:, j]*seen[:, i])
    signed = truth * poems[:, i] * poems[:, j]
    if (n, r, abs(truth[0]).sum()) != (41, 51, 779):
        raise ValueError("Reference coverage differs")

    def orders(rows):
        scores = [values(row) for row in rows]
        return {k: np.sign([float(scores[u][k] - scores[v][k]) for u, v in zip(i, j)]).astype(int)
                for k in scores[0]}

    first, second = orders(a), orders(b)
    tied = first["cwr"] == 0
    same = np.array([a[u]["cwr"]["states"] == a[v]["cwr"]["states"] for u, v in zip(i, j)])
    figurative = "form.poetry.general_poetry.figurative"
    for u, v in zip(i[tied & ~same], j[tied & ~same]):
        left, right = (a[k]["cwr"]["states"] for k in (u, v))
        if (left.keys() != right.keys() or {k for k in left if left[k] != right[k]} != {figurative}
                or {left[figurative], right[figurative]} != {"YES", "NOT_APPLICABLE"}):
            raise ValueError("Other differences inside canonical ties")
    if np.any(same & ~tied) or np.any(tied & (second["cwr"] != 0)):
        raise ValueError("Original verdict or repeat tie population differs")
    groups = {}
    for name, mask in {"same_states": same, "different_states": tied & ~same,
                       "same_states_direct_tie": same & (first["direct"] == 0)}.items():
        strict = mask & (truth[0] != 0)
        w = signed[:, mask]
        denom = abs(w).sum(axis=1)
        result = {"pairs": int(strict.sum())}
        if name == "different_states":
            applicable = np.array([int(row["cwr"]["states"][figurative] == "YES") for row in a])
            direction = applicable[i] - applicable[j]
            with np.errstate(invalid="ignore", divide="ignore"):
                net = (w @ direction[mask]) / denom
            result["figurative_yes_higher"] = dict(
                correct=int((strict & (truth[0]*direction > 0)).sum()), net=interval(net))
        nets = {}
        for key in ("confidence", "graded", "direct", "words"):
            x, y = first[key], second[key]
            keep = (x*y == 1)
            stable = keep*x
            with np.errstate(invalid="ignore", divide="ignore"):
                nets[key] = (w @ stable[mask]) / denom
            if key == "words":
                result["word_net"] = interval(nets[key])
                continue
            def count(condition):
                return int((strict & condition).sum())

            result[key] = dict(correct=count(stable*truth[0] == 1),
                               wrong=count(stable*truth[0] == -1),
                               flipped=count(x*y == -1), became_tied=count((x != 0) & (y == 0)),
                               tied_twice=count((x == 0) & (y == 0)),
                               newly_strict=count((x == 0) & (y != 0)), net=interval(nets[key]))
        for key in ("confidence", "graded", "direct"):
            result[key]["minus_words"] = interval(nets[key] - nets["words"])
            if key != "direct":
                result[key]["minus_direct"] = interval(nets[key] - nets["direct"])
        groups[name] = result
    if [g["pairs"] for g in groups.values()] != [480, 185, 140]:
        raise ValueError("First-pass tie groups differ")
    return dict(seed=SEED, draws=DRAWS, groups=groups, first=FIRST, repeat=REPEAT, readers=READERS)


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]), indent=2, sort_keys=True, allow_nan=False))
