"""Read only the frozen development items' two meaningfulness means."""
from decimal import Decimal
from pathlib import Path
import json
import sys

import numpy as np

from prepare import manifest, prepare, sheets


def development(path):
    rows = prepare(path)
    if manifest(rows) != json.loads(Path(__file__).with_name("manifest.json").read_text()):
        raise ValueError("Input manifest changed")
    dev = {r["target"]: r for r in rows if not r["reserve"]}
    strings, sheet = next(sheets(path))
    matched = []
    for row in sheet[3:]:
        cells = {c.get("r").rstrip("0123456789"): c for c in row}
        if "A" not in cells or cells["A"].get("t") != "s":
            continue
        target = strings[int(cells["A"].findtext("{*}v"))]
        if target not in dev:
            continue
        means = [round(Decimal(cells[k].findtext("{*}v")) * 100) for k in ("T", "AH")]
        if not all(100 <= m <= 500 for m in means):
            raise ValueError("Unexpected scale")
        matched.append(dict(dev.pop(target), out=means[0], inside=means[1], gain=means[1]-means[0]))
    if dev:
        raise ValueError("Missing development items")
    return matched


def analyze(rows):
    def column(key):
        return np.array([r[key] for r in rows])

    authors, ids = np.unique(column("author"), return_inverse=True)
    rng = np.random.default_rng(105634)
    weights = np.vstack([np.ones(6), rng.multinomial(6, [1/6]*6, 4000)])[:, ids]

    def estimate(values):
        valid = values[1:][np.isfinite(values[1:])]
        return dict(point=float(values[0]), ci95=np.percentile(valid, [2.5, 97.5]).tolist(),
                    undefined=4000-len(valid))

    def support(v):
        return dict(floor=int(sum(v == 100)), ceiling=int(sum(v == 500)),
                    near_floor=int(sum(v <= 140)), near_ceiling=int(sum(v >= 460)))

    gain = column("gain")
    i, j = np.triu_indices(len(rows), 1)
    order = np.sign(gain[i] - gain[j])
    pair = weights[:, i] * weights[:, j]
    denom = pair @ abs(order)
    methods = {}
    for key in ("length", "brevity", "recurrence", "constant"):
        x = column(key) if key != "constant" else np.zeros(len(rows))
        status = np.sign(x[i] - x[j]) * order
        with np.errstate(invalid="ignore"):
            credit = .5 + .5*(pair @ status)/denom
        methods[key] = dict(credit=estimate(credit), correct=int(sum(status > 0)),
                            tied=int(sum((status == 0) & (order != 0))), reversed=int(sum(status < 0)))
        if key == "recurrence":
            within = (ids[i] == ids[j]) & (order != 0)
            sensitivity = dict(nonzero_items=int(sum(x > 0)), nonzero_authors=len(set(ids[x > 0])),
                               within_correct=int(sum(status[within] > 0)),
                               within_tied=int(sum(status[within] == 0)),
                               within_reversed=int(sum(status[within] < 0)))
    return dict(items=len(rows), authors=len(authors), strict=int(denom[0]),
                human_ties=int(sum(order == 0)), positive=int(sum(gain > 0)),
                unchanged=int(sum(gain == 0)), negative=int(sum(gain < 0)),
                mean_gain=estimate((weights @ gain)/weights.sum(axis=1)/100),
                no_change_mae=estimate((weights @ abs(gain))/weights.sum(axis=1)/100),
                outside=support(column("out")), inside=support(column("inside")),
                methods=methods, posthoc_recurrence=sensitivity, seed=105634, draws=4000)


if __name__ == "__main__":
    print(json.dumps(analyze(development(sys.argv[1])), indent=2, sort_keys=True, allow_nan=False))
