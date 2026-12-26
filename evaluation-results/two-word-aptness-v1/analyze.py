"""Paired component bootstrap for frozen development predictions."""
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from partition import partition

PIN = "f7528a158134510940d874089323d45e912b31f45b949ed2ea42dfecbb9f2877"


def interval(x):
    valid = x[1:][np.isfinite(x[1:])]
    return dict(point=float(x[0]), undefined=4000-len(valid),
                ci95=np.percentile(valid, [2.5, 97.5]).tolist())


def inputs(source, predictions):
    groups, rows = partition(source)
    raw = Path(predictions).read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Predictions changed")
    pred = json.loads(raw)["rows"]
    ids = [i for g in groups for i in g]
    if set(pred) != set(map(str, ids)):
        raise ValueError("Mismatched predictions")
    group = np.repeat(np.arange(len(groups)), list(map(len, groups)))

    def field(key):
        return np.array([Decimal(rows[i][key]) for i in ids])

    alone, context = np.array([pred[str(i)] for i in ids]).mean(axis=2).T
    methods = dict(lift=np.round(context-alone, 6), sentence=np.round(context, 6),
                   isolated=np.round(alone, 6), words=np.array([len(rows[i]["context"].split()) for i in ids]),
                   concrete=field("CON"), familiar=field("FAMc"), constant=np.zeros(len(ids)))
    targets = dict(aptness=field("APTc"), change=field("APTc")-field("APTi"))
    return ids, rows, group, methods, targets


def compare(group, methods, targets, contrasts, split_familiarity=False):
    rng = np.random.default_rng(20261226)
    weights = np.vstack([np.ones(74), rng.multinomial(74, [1/74]*74, 4000)])
    results = {}
    i, j = np.triu_indices(len(group), 1)

    def order(x):
        return (x[i] > x[j]).astype(int) - (x[i] < x[j]).astype(int)

    for name, target in targets.items():
        truth = order(target)
        scopes = {"all": np.ones(len(i), dtype=bool), "within": group[i] == group[j]}
        if name == "aptness" and split_familiarity:
            # Exploratory partition after the primary comparison.
            alignment = order(methods["familiar"])*truth
            scopes.update(less_familiar=alignment < 0, more_familiar=alignment > 0)
        for scope, mask in scopes.items():
            keep = mask & (truth != 0)
            stats, rates = {}, {}

            def total(values):
                counts = np.zeros((74, 74))
                np.add.at(counts, (group[i[keep]], group[j[keep]]), values)
                return np.einsum("bi,ij,bj->b", weights, counts, weights)

            denom = total(1)
            for key, x in methods.items():
                if name == key:
                    continue
                signed = (order(x)*truth)[keep]
                with np.errstate(invalid="ignore"):
                    rates[key] = .5 + .5*total(signed)/denom
                stats[key] = dict(correct=int(sum(signed > 0)), tied=int(sum(signed == 0)),
                                  wrong=int(sum(signed < 0)), credit=interval(rates[key]))
            for key, rate in rates.items():
                for contrast in contrasts:
                    stats[key][contrast+"_minus"] = interval(rates[contrast]-rate)
            results[name+"_"+scope] = dict(strict=int(sum(keep)), ties=int(sum(mask & ~keep)), methods=stats)
    return results


def analyze(source, predictions):
    ids, _, group, methods, targets = inputs(source, predictions)
    results = compare(group, methods, targets, ["lift"], split_familiarity=True)
    main = results["aptness_all"]["methods"]
    passed = (main["lift"]["credit"]["point"] >= .60
              and all(main[k]["lift_minus"]["point"] >= .03 for k in ("sentence","isolated","words","constant"))
              and main["isolated"]["lift_minus"]["ci95"][0] > 0)
    return dict(items=len(ids), groups=len(set(group)), results=results, passed=passed,
                distinct={k:len(set(x)) for k,x in (methods | targets).items()},
                seed=20261226, draws=4000)


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]), sort_keys=True, indent=2, allow_nan=False))
