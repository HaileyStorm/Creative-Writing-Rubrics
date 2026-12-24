"""Apply longer-first to exact direct ties separately on each available pass."""
from fractions import Fraction
import json
from pathlib import Path
import runpy
import sys

import numpy as np

from repeat_metrics import DRAWS, FIRST, READERS, SEED, interval, load, matched_inputs


def measure(passes, words, means, votes=None):
    n = len(words)
    i, j = np.triu_indices(n, 1)
    rng = np.random.default_rng(SEED)

    def draws(size):
        return np.vstack([np.ones(size, dtype=np.int64),
                          rng.multinomial(size, np.full(size, 1/size), DRAWS)])

    def direction(x):
        return np.array([(x[a] > x[b]) - (x[a] < x[b]) for a, b in zip(i, j)])

    if votes is None:
        truth = direction(means)[None, :]
    else:
        readers = draws(votes.shape[1])
        totals, seen = readers @ votes.T, readers @ (votes > 0).T
        truth = np.sign(totals[:, i]*seen[:, j] - totals[:, j]*seen[:, i])
    counts = draws(n)
    signed = truth * counts[:, i] * counts[:, j]
    denom = abs(signed).sum(axis=1)
    if not denom.all():
        raise ValueError("Empty draw")
    strict = truth[0] != 0

    def credit(order):
        return .5 + .5*(signed @ order)/denom

    length = direction(words)
    baseline = credit(length)
    out = dict(items=n, strict=int(strict.sum()), words=interval(baseline), passes=[])
    direct = [direction(x) for x in passes]
    hybrid = [np.where(d == 0, length, d) for d in direct]
    for d, h in zip(direct, hybrid, strict=True):
        score = credit(h)
        changes = (h-d)*truth[0]
        out["passes"].append(dict(direct=interval(credit(d)), hybrid=interval(score),
            minus_direct=interval(score-credit(d)), minus_words=interval(score-baseline),
            right=int((changes > 0).sum()), wrong=int((changes < 0).sum()),
            remaining=int(((h == 0) & strict).sum())))
    if len(passes) == 2:
        net = {}
        for name, (a, b) in (("direct", direct), ("hybrid", hybrid)):
            stable = np.where(a == b, a, 0)
            net[name] = (signed @ stable)/denom
            outcome = stable*truth[0]
            out[name] = dict(right=int((outcome > 0).sum()), wrong=int((outcome < 0).sum()),
                flipped=int(((a*b < 0) & strict).sum()),
                tied_once=int((((a == 0) != (b == 0)) & strict).sum()),
                tied_twice=int(((a == 0) & (b == 0) & strict).sum()), net=interval(net[name]))
        out["net_change"] = interval(net["hybrid"] - net["direct"])
        a, b = direct
        replay = np.where((a == 0) & (b == 0), length, 0)
        fixed = (signed @ replay)/denom
        out["fixed_length_only"] = dict(right=int((replay*truth[0] > 0).sum()),
            wrong=int((replay*truth[0] < 0).sum()), net=interval(fixed))
        out["net_change_excluding_fixed"] = interval(net["hybrid"] - net["direct"] - fixed)
    return out


def analyze(root, first, second, readers, pin):
    old = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            "hbq-poetry-confidence-scoring-step-20261221/analyze.py"))
    result = dict(seed=SEED, draws=DRAWS, first=FIRST, second=pin, readers=READERS)
    folders = ("poetry-sensory-reader-20261216", "on006648-imagery-expansion-20261217")
    used = set()
    for folder, spec in zip(folders, old["PANELS"], strict=True):
        base = Path(root)/folder
        rows = load(base/"predictions-v1.private.json", spec["predictions_sha256"])["rows"]
        refs = load(base/"reader-means-v1.private.json", spec["references_sha256"])["case_means"]
        if len(rows) != spec["cases"]:
            raise ValueError("Incomplete panel")
        for x, y in zip(rows, refs, strict=True):
            if x["item_id"] in used or any(x[k] != y[k] for k in old["IDENTITY"]):
                raise ValueError("Unmatched or duplicate poem")
            used.add(x["item_id"])
        result[spec["name"]] = measure([[x["direct"]["score"] for x in rows]],
            [x["words"] for x in rows],
            [Fraction(y["panels"]["all_behavioral"]["mean_exact"]) for y in refs])
    a, b, votes, _ = matched_inputs(first, second, readers, pin)
    if any(x["item_id"] in used for x in load(first, FIRST)["rows"]):
        raise ValueError("Panel overlap")
    result["repeat_41"] = measure([[x["direct"] for x in p] for p in (a, b)],
                                  [x["words"] for x in a], None, votes)
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]), indent=2, sort_keys=True, allow_nan=False))
