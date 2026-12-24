"""Compare complete, independently verified development projections only."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from analyze import development
from design import FIELDS, canonical, digest, plan
from prepare import prepare

PLAN = "9f37d820e8756f6099019119c6876d932946e067dd0be6f2dab72fdb1da4c94e"


def inputs(path, projection, pin):
    frozen = plan(path)
    raw = Path(projection).read_bytes()
    if digest(canonical(frozen)) != PLAN or sha256(raw).hexdigest() != pin:
        raise ValueError("Changed plan or prediction projection")
    saved = json.loads(raw)
    if saved["plan"] != PLAN or len(saved["rows"]) != 176:
        raise ValueError("Incomplete projection")
    scores = {arm: np.zeros((2, 2, 22), dtype=int) for arm in ("direct", "link")}
    leaves = np.zeros((2, 2, 22, 4), dtype=int)
    for row, expected in zip(saved["rows"], frozen["schedule"], strict=True):
        if row["slot"] != expected["slot"] or row["prompt_sha256"] != expected["prompt_sha256"]:
            raise ValueError("Unmatched prediction")
        t, i, condition, arm = expected["slot"]
        c = int(condition == "context")
        r = row["result"]
        if arm == "link":
            if set(r) != set(FIELDS) or any(type(v) is not bool for v in r.values()):
                raise ValueError("Unexpected diagnostic")
            leaves[t, c, i] = [r[k] for k in FIELDS]
            scores[arm][t, c, i] = 1 + sum(r.values())
        else:
            if set(r) != {"score"} or type(r["score"]) is not int or not 1 <= r["score"] <= 5:
                raise ValueError("Unexpected direct rating")
            scores[arm][t, c, i] = r["score"]
    by_target = {r["target"]: r for r in development(path)}
    refs = [by_target[r["target"]] for r in prepare(path) if not r["reserve"]]
    return refs, scores, leaves, saved["terminal_sha256"]


def estimate(series):
    valid = series[1:][np.isfinite(series[1:])]
    return dict(point=float(series[0]) if np.isfinite(series[0]) else None,
                undefined=4000-len(valid),
                ci95=np.percentile(valid, [2.5, 97.5]).tolist() if len(valid) else None)


def tied_gains(refs, scores, leaves):
    """Separate lost information from absent distinctions on strict reader pairs."""
    gain = np.array([r["gain"] for r in refs])
    i, j = np.triu_indices(len(refs), 1)
    truth = np.sign(gain[i] - gain[j])
    delta = leaves[:, 1] - leaves[:, 0]
    tied = (delta[:, i].sum(axis=2) == delta[:, j].sum(axis=2)) & (truth != 0)
    same_change = (delta[:, i] == delta[:, j]).all(axis=2)
    same_answers = (leaves[:, :, i] == leaves[:, :, j]).all(axis=(1, 3))
    direct = scores["direct"][:, 1] - scores["direct"][:, 0]
    signed = np.sign(direct[:, i] - direct[:, j]) * truth
    persistent = tied.all(axis=0)
    result = {}
    for name, mask, identical, linear in (
        ("first", tied[0], same_answers[0], same_change[0]),
        ("second", tied[1], same_answers[1], same_change[1]),
        ("both", persistent, same_answers.all(axis=0), same_change.all(axis=0)),
    ):
        result[name] = dict(tied=int(mask.sum()), identical_answers=int(sum(mask & identical)),
                            same_changes_only=int(sum(mask & linear & ~identical)),
                            different_changes=int(sum(mask & ~linear)))
    for name, mask in (("all", persistent), ("identical", persistent & same_answers.all(axis=0))):
        result["direct_on_" + name] = dict(
            right_twice=int(sum(mask & (signed == 1).all(axis=0))),
            wrong_twice=int(sum(mask & (signed == -1).all(axis=0))),
            reversed=int(sum(mask & (signed.prod(axis=0) < 0))),
            tied_at_least_once=int(sum(mask & (signed == 0).any(axis=0))))
    return result


def compare(refs, scores, leaves):
    authors, ids = np.unique([r["author"] for r in refs], return_inverse=True)
    if len(authors) != 6 or len(refs) != 22:
        raise ValueError("Wrong development panel")
    rng = np.random.default_rng(105634)
    weights = np.vstack([np.ones(6), rng.multinomial(6, [1/6]*6, 4000)])[:, ids]
    i, j = np.triu_indices(len(refs), 1)
    pair = weights[:, i] * weights[:, j]

    def average(v):
        return (weights @ v)/weights.sum(axis=1)

    def measure(x, y):
        truth = np.sign(y[i]-y[j])
        denom = pair @ abs(truth)
        a, b = np.sign(x[:, i]-x[:, j])
        stable = np.where(a == b, a, 0)
        drift = abs(x[0]-x[1])
        with np.errstate(invalid="ignore"):
            draws = dict(net=(pair @ (stable*truth))/denom, drift=average(drift),
                         stable_rate=(pair @ (stable != 0))/pair.sum(axis=1),
                         correct_both_rate=(pair @ (stable*truth > 0))/denom)
            passes = []
            for t, order in enumerate((a, b)):
                status = order * truth
                draws[f"credit{t}"] = .5 + .5*(pair @ status)/denom
                draws[f"mae{t}"] = average(abs(x[t]-y/100))
                passes.append(dict(right=int(sum(status > 0)), wrong=int(sum(status < 0)),
                                   tied=int(sum((order == 0) & (truth != 0)))))
        draws["mae"] = (draws["mae0"] + draws["mae1"])/2
        ranks = dict(right_twice=int(sum(stable*truth > 0)), wrong_twice=int(sum(stable*truth < 0)),
                     reversed=int(sum(a*b < 0)), tied_twice=int(sum((a == 0) & (b == 0))),
                     tied_once=int(sum((a == 0) != (b == 0))),
                     stable_strict=int(sum(a*b > 0)))
        if sum(ranks[k] for k in ("reversed", "tied_twice", "tied_once", "stable_strict")) != len(i):
            raise ValueError("Incomplete rank partition")
        return draws, dict(strict=int(denom[0]), passes=passes, ranks=ranks, max_drift=int(max(drift)),
                           unchanged=int(sum(drift == 0)), estimates={k: estimate(v) for k,v in draws.items()})

    results = {}
    for c, key in enumerate(("out", "inside", "gain")):
        truth = np.array([r[key] for r in refs])
        arms, draws = {}, {}
        for arm, panel in scores.items():
            x = panel[:, c] if c < 2 else panel[:, 1]-panel[:, 0]
            draws[arm], arms[arm] = measure(x, truth)
            lo, hi = (1, 5) if c < 2 else (-4, 4)
            for row, v in zip(arms[arm]["passes"], x):
                row.update(floor=int(sum(v == lo)), ceiling=int(sum(v == hi)),
                           distinct=len(set(v)), mean=float(v.mean()))
        gap = {k: estimate(v-draws["direct"][k]) for k, v in draws["link"].items()}
        results[key] = dict(**arms, link_minus_direct=gap)
        if key == "gain":
            # Post hoc: most linked ratings went from 4 to 5.
            constant = average(abs(truth/100 - 1))
            results["posthoc_plus_one"] = dict(
                mae=estimate(constant),
                link_minus_constant=estimate(draws["link"]["mae"] - constant),
                direct_minus_constant=estimate(draws["direct"]["mae"] - constant))
    gap = results["gain"]["link_minus_direct"]
    results["tied_gains"] = tied_gains(refs, scores, leaves)
    results["replication_screen"] = (gap["net"]["ci95"] is not None and gap["net"]["ci95"][0] > 0
                                     and gap["mae"]["point"] <= 0
                                     and all(gap[f"credit{t}"]["point"] > 0 for t in (0, 1)))
    results["answers"] = {
        key: dict(yes=leaf.sum(axis=2).tolist(),
                  repeat_changes=(leaf[0] != leaf[1]).sum(axis=1).tolist(),
                  gained=(leaf[:, 0] < leaf[:, 1]).sum(axis=1).tolist(),
                  lost=(leaf[:, 0] > leaf[:, 1]).sum(axis=1).tolist())
        for key, leaf in zip(FIELDS, leaves.transpose(3, 0, 1, 2), strict=True)}
    return results


if __name__ == "__main__":
    refs, scores, leaves, terminal = inputs(*sys.argv[1:])
    result = compare(refs, scores, leaves)
    result.update(plan=PLAN, terminal_sha256=terminal, projection_sha256=sys.argv[3],
                  items=len(refs), pairs=231, seed=105634, draws=4000)
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
