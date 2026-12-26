"""Disjoint reader selection and evaluation on the frozen development panel."""
import csv
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path
import sys

import numpy as np

from analyze import PIN
from partition import partition

RATINGS = "f828315f08918b77acd2edc0c7763f9f40c38a73ec3e9a4429b2e868e4dd7d12"


def inputs(source, predictions, ratings):
    _, rows = partition(source)
    raw, votes = Path(predictions).read_bytes(), Path(ratings).read_bytes()
    if sha256(raw).hexdigest() != PIN or sha256(votes).hexdigest() != RATINGS:
        raise ValueError("Unexpected input")
    pred = json.loads(raw)["rows"]
    ids = sorted(rows)
    items = {rows[i]["item"]: t for t, i in enumerate(ids)}
    panel = {}
    for r in csv.DictReader(io.StringIO(votes.decode())):
        if r["item"] not in items or r["context"] != "1":
            continue
        col = panel.setdefault(r["workerid"], np.zeros(len(ids), dtype=int))
        j = items[r["item"]]
        if col[j]:
            raise ValueError("Duplicate rating")
        col[j] = int(r["rating"])
    scores = np.stack([panel[k] for k in sorted(panel)])
    if scores.shape != (25, 143) or scores.min() < 1 or scores.max() > 7:
        raise ValueError("Invalid panel")
    if any(Decimal(int(total))/25 != Decimal(rows[i]["APTc"])
           for i, total in zip(ids, scores.sum(axis=0), strict=True)):
        raise ValueError("Contextual means do not match")
    alone, sentence = np.array([pred[str(i)] for i in ids]).mean(axis=2).T
    methods = dict(lift=np.round(sentence-alone, 6), sentence=np.round(sentence, 6),
                   isolated=np.round(alone, 6), words=np.array([len(rows[i]["context"].split()) for i in ids]))
    for key, field in (("concrete", "CON"), ("familiar", "FAMc")):
        methods[key] = np.array([Decimal(rows[i][field]) for i in ids])
    return scores, methods


def summary(x):
    valid = x[np.isfinite(x)]
    return dict(mean=float(valid.mean()), split95=np.percentile(valid, [2.5, 97.5]).tolist(),
                undefined=len(x)-len(valid))


def analyze(scores, methods):
    i, j = np.triu_indices(scores.shape[1], 1)
    directions = np.stack([(v[i] > v[j]).astype(int)-(v[i] < v[j]).astype(int)
                           for v in methods.values()]).astype(np.int8)
    familiar = directions[list(methods).index("familiar")]
    rng = np.random.default_rng(20261226)
    halves = np.stack([rng.permutation(25)[:12] for _ in range(4000)])
    selection = scores[halves].sum(axis=1)
    evaluation = scores.sum(axis=0)-selection
    parts = {k: [] for k in ("all", "less", "more")}
    for start in range(0, len(halves), 50):
        a, b = [np.sign(v[start:start+50, i]-v[start:start+50, j]).astype(np.int8)
                for v in (selection, evaluation)]
        for key, mask in (("all", np.ones_like(a, dtype=bool)),
                          ("less", a*familiar < 0), ("more", a*familiar > 0)):
            signed = b*mask
            strict = np.abs(signed).sum(axis=1)
            status = signed*a
            counts = [mask.sum(axis=1), (status > 0).sum(axis=1), (status < 0).sum(axis=1),
                      (mask & (b == 0)).sum(axis=1), ((signed != 0) & (a == 0)).sum(axis=1)]
            net = [(signed*d).sum(axis=1) for d in directions] + [status.sum(axis=1)]
            with np.errstate(invalid="ignore"):
                credit = .5 + .5*np.stack(net)/strict
            parts[key].append(np.vstack([counts, credit]))
    out = {}
    for key, batches in parts.items():
        data = np.hstack(batches)
        names = ("selected", "agree", "reverse", "test_tie", "selector_only_tie")
        if not np.array_equal(data[0], data[1:5].sum(axis=0)):
            raise ValueError("Incomplete transition counts")
        out[key] = dict(counts={name: summary(x) for name, x in zip(names, data[:5], strict=True)},
                        methods={k: dict(credit=summary(x), lift_minus=summary(data[5]-x))
                                 for k, x in zip([*methods,"selector"], data[5:], strict=True)})
    return dict(splits=4000, seed=20261226, items=143, selectors=12, evaluators=13, results=out)


if __name__ == "__main__":
    print(json.dumps(analyze(*inputs(*sys.argv[1:])), indent=2, sort_keys=True, allow_nan=False))
