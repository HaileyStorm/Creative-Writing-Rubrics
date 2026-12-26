"""How much does the contextual judgment add over assuming a perfect five?"""
import json
import sys

import numpy as np

from compare import estimate, inputs

PIN = "62a83e7d4e11fe08a6a3f5ea7b9cc2c7d233122f5b5e785899875b127b471cba"


def analyze(workbook, projection):
    refs, scores, _, _ = inputs(workbook, projection, PIN)
    authors, ids = np.unique([r["author"] for r in refs], return_inverse=True)
    if len(authors) != 6 or len(refs) != 22:
        raise ValueError("Unexpected development panel")
    rng = np.random.default_rng(105634)
    w = np.vstack([np.ones(6), rng.multinomial(6, [1/6]*6, 4000)])[:, ids]
    y = np.array([r["gain"] for r in refs])
    i, j = np.triu_indices(len(refs), 1)
    truth = np.sign(y[i]-y[j])
    pair = w[:, i]*w[:, j]
    denom = pair @ abs(truth)

    def measure(x):
        a, b = np.sign(x[:, i]-x[:, j])
        stable = np.where(a == b, a, 0)
        status = stable*truth
        ranks = dict(right_twice=int(sum(status > 0)), wrong_twice=int(sum(status < 0)),
                     reversed=int(sum(a*b < 0)), tied_twice=int(sum((a == 0) & (b == 0))),
                     tied_once=int(sum((a == 0) != (b == 0))))
        with np.errstate(invalid="ignore"):
            draws = dict(net=(pair @ status)/denom,
                         mae=(w @ abs(x-y/100).mean(axis=0))/w.sum(axis=1),
                         drift=(w @ abs(x[0]-x[1]))/w.sum(axis=1))
            for t, order in enumerate((a, b)):
                draws[f"credit{t}"] = .5 + .5*(pair @ (order*truth))/denom
        return draws, ranks, np.stack([a, b])*truth

    results = {}
    for key, panel in scores.items():
        actual, ranks, a = measure(panel[:, 1]-panel[:, 0])
        control, base, b = measure(5-panel[:, 0])
        changes = []
        for x, z in zip(a, b):
            changes.append(dict(improved=int(sum(x > z)), worsened=int(sum(x < z)),
                                unchanged=int(sum((x == z) & (truth != 0))),
                                half_steps=int(sum(x-z))))
        results[key] = dict(actual=ranks, headroom=base, changes=changes,
                            improved_twice=int(sum((a > b).all(axis=0))),
                            worsened_twice=int(sum((a < b).all(axis=0))),
                            altered_twice=int(sum((panel[:, 1] != 5).all(axis=0))),
                            altered_items=(panel[:, 1] != 5).sum(axis=1).tolist(),
                            headroom_rates={k: estimate(v) for k, v in control.items()},
                            actual_minus_headroom={k: estimate(v-control[k]) for k, v in actual.items()})
    return dict(methods=results, strict=int(denom[0]), draws=4000, seed=105634, projection_sha256=PIN)


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]), indent=2, sort_keys=True, allow_nan=False))
