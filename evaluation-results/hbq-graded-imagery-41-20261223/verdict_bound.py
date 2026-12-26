"""Retrospective bounds for any scalar remapping of the six verdicts."""
import json
from pathlib import Path
import sys

import numpy as np

from combine import REPEAT
from repeat_metrics import FIRST, READERS, load, matched_inputs


def rankings(n):
    """Every ordered partition, including tied classes, once."""
    if n == 1:
        yield (0,)
        return
    for prefix in rankings(n-1):
        levels = max(prefix)+1
        for k in range(levels):
            yield prefix+(k,)
        for k in range(levels+1):
            yield tuple(x+(x >= k) for x in prefix)+(k,)


def summarize(signs, truth, retain, direct):
    """Maximize each statistic separately, including after each omission."""
    signed = truth[:, None] * retain
    counts = abs(signed).sum(axis=0)

    def metrics(u, v):
        yield "first", .5 + .5*(u @ signed)/counts
        yield "repeat", .5 + .5*(v @ signed)/counts
        yield "net_stable", (np.where(u == v, u, 0) @ signed)/counts

    observed = dict(metrics(*direct))
    result = {"strict": int(counts[0])}
    for key, values in metrics(*signs):
        upper = values.max(axis=0)
        gap = observed[key] - upper
        result[key] = dict(maximum=float(upper[0]), direct=float(observed[key][0]),
                           direct_minus_max=float(gap[0]),
                           omit_one_gap=[float(min(gap[1:])), float(max(gap[1:]))])
    return result


def analyze(root):
    x, y = root/"predictions-v1.private.json", root/"repeat-v1.private.json"
    a, b, votes, _ = matched_inputs(x, y, root/"reader-means-v1.private.json", REPEAT)
    covered = np.flatnonzero(votes.any(axis=1))
    if len(covered) != 40:
        raise ValueError("Expected 40 rated poems")
    panels = []
    for path, pin in ((x, FIRST), (y, REPEAT)):
        rows = load(path, pin)["rows"]
        panels.append([tuple(sorted(rows[i]["cwr"]["states"].items())) for i in covered])
    states = sorted(set(panels[0] + panels[1]))
    if len(states) != 6:
        raise ValueError("Unexpected signature count")
    i, j = np.triu_indices(len(covered), 1)
    retain = np.column_stack([np.ones(len(i), dtype=bool)] +
                             [(i != k) & (j != k) for k in range(len(covered))])
    v = votes[covered].astype(np.int64)
    sums, seen = v.sum(axis=1), (v > 0).sum(axis=1)
    shared = (v[i] > 0) & (v[j] > 0)
    if not shared.any(axis=1).all():
        raise ValueError("Missing shared readers")
    targets = dict(means=np.sign(sums[i]*seen[j] - sums[j]*seen[i]),
                   shared=np.sign(((v[i]-v[j])*shared).sum(axis=1)))
    direct = []
    for panel in (a, b):
        r = [panel[k]["direct"] for k in covered]
        direct.append(np.array([(r[l] > r[h]) - (r[l] < r[h]) for l,h in zip(i,j)]))

    output = dict(first=FIRST, repeat=REPEAT, readers=READERS)
    for name, features in (("all", panels),
                           ("imagery", [[tuple((k,s) for k,s in row if k.endswith(
                               (".image_concrete", ".image_relation"))) for row in p] for p in panels])):
        labels = sorted(set(features[0]+features[1]))
        if name == "imagery" and any(len(row) != 2 for row in labels):
            raise ValueError("Expected both imagery questions")
        ranks = np.array(list(rankings(len(labels))), dtype=np.int8)
        signs = []
        for panel in features:
            scores = ranks[:, [labels.index(row) for row in panel]]
            signs.append(np.sign(scores[:, i]-scores[:, j]))
        output[name] = dict(signatures=len(labels), rankings=len(ranks),
                            forced_ties=[int((s == 0).all(axis=0).sum()) for s in signs],
                            **{k: summarize(signs, t, retain, direct) for k,t in targets.items()})
    # Even a rule allowed to inspect both verdict vectors at once consumes
    # both readings. Its one ranking has no independent repeat here.
    joint = list(zip(*panels, strict=True))
    labels = sorted(set(joint))
    if len(labels) != 6:
        raise ValueError("Unexpected joint signature count")
    ranks = np.array(list(rankings(len(labels))), dtype=np.int8)
    scores = ranks[:, [labels.index(row) for row in joint]]
    orders = np.sign(scores[:, i]-scores[:, j])
    output["joint"] = dict(signatures=len(labels), rankings=len(ranks),
                           forced_ties=int((orders == 0).all(axis=0).sum()))
    for key, truth in targets.items():
        signed = truth[:, None] * retain
        upper = .5 + .5*(orders @ signed).max(axis=0)/abs(signed).sum(axis=0)
        gap = .5 + .5*(direct[0] @ signed)/abs(signed).sum(axis=0) - upper
        output["joint"][key] = dict(maximum=float(upper[0]),
                                    first_direct_minus_max=float(gap[0]),
                                    omit_one_gap=[float(min(gap[1:])), float(max(gap[1:]))])
    return output


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1])), indent=2, sort_keys=True, allow_nan=False))
