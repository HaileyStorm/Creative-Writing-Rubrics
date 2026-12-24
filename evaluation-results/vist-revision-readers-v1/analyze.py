"""Leave the focal reader out of both versions; inspect development labels only."""
from collections import Counter, defaultdict
import json
import sys
import numpy as np

from design import partition, read, PINS, TEAMS

AXES = ("focused", "coherent", "detailed", "share", "human", "grounded")
SEED = 1658


def sign(x):
    return (x > 0) - (x < 0)


def collect(paths):
    groups, overlap = partition(paths)
    panels = defaultdict(lambda: defaultdict(dict))
    endpoints = {t: {k: Counter() for k in AXES} for t in TEAMS}
    for m, path in zip(PINS, paths, strict=True):
        for r in read(path, m):
            case = (m, r["story_id"])
            t = r["team"]
            if groups[case] >= 55 or t not in TEAMS:
                continue
            v = {k: int(r[k]) for k in AXES}
            if not all(1 <= x <= 5 for x in v.values()):
                raise ValueError("Unexpected scale")
            for k, x in v.items():
                endpoints[t][k][x] += 1
            v["craft"] = sum(v[k] for k in AXES[:3])
            panels[case][t][r["workerId"]] = v
    slots = []
    for case, panel in sorted(panels.items()):
        a, b = (panel[t] for t in TEAMS)
        shared = a.keys() & b.keys()
        if not len(a) == len(b) == 5 or len(shared) != overlap[case]:
            raise ValueError("Incomplete development case")
        for reader in sorted(shared):
            h = sign(b[reader]["share"] - a[reader]["share"])
            def predict(key, matched=False, include_self=False):
                def total(values):
                    return sum(v[key] for w, v in values.items()
                               if (include_self or w != reader) and (not matched or w in shared))
                return sign(total(b) - total(a))
            pred = {k: predict(k) for k in (*AXES, "craft")}
            pred.update(always_edit=1, tie=0)
            # Post-hoc leakage controls only; never used by the replication screen.
            for k in ("craft", "share"):
                pred[k+"_self_included"] = predict(k, include_self=True)
            if len(shared) > 1:
                for k in ("craft", "share"):
                    pred[k+"_matched"] = predict(k, True)
            slots.append((case[0], groups[case], reader, h, pred))
    if len(panels) != 149 or len(slots) != sum(n for k,n in overlap.items() if groups[k] < 55):
        raise ValueError("Wrong coverage")
    return slots, endpoints


def summarize(rows, sampled):
    targets = Counter(x[3] for x in rows)
    strict = [x for x in rows if x[3]]
    g = np.array([x[1] for x in strict])
    readers = np.array([x[2] for x in strict])
    draws = sampled[:, g]
    denom = draws.sum(axis=1)
    keep = readers[None, :] != np.unique(readers)[:, None]
    def stats(v):
        boot = draws @ v / denom
        omit = keep @ v / keep.sum(axis=1)
        return dict(point=float(v.mean()), ci95=np.percentile(boot, [2.5, 97.5]).tolist(),
                    omit_reader=[float(omit.min()), float(omit.max())])
    metrics, credits = {}, {}
    for k in sorted(set.intersection(*(set(x[4]) for x in rows))):
        status = np.array([x[3]*x[4][k] for x in strict])
        credits[k] = (status+1)/2
        metrics[k] = dict(right=int(sum(status > 0)), wrong=int(sum(status < 0)),
                          tied=int(sum(status == 0)), credit=stats(credits[k]))
    differences = {k+"_minus_"+m: stats(credits[k]-credits[m]) for k,m in (
        ("craft","share"), ("craft","always_edit"), ("share","always_edit"),
        ("craft_matched","craft"), ("share_matched","share"), ("craft_matched","share_matched"),
        ("craft_self_included","craft"), ("share_self_included","share"))
        if k in credits and m in credits}
    return dict(edit=targets[1], original=targets[-1], equal=targets[0], strict=len(strict),
                readers=len(set(readers)), groups=len(set(g)), methods=metrics, differences=differences)


def analyze(paths):
    rows, endpoints = collect(paths)
    rng = np.random.default_rng(SEED)
    sampled = rng.multinomial(55, [1/55]*55, 4000)
    pooled = summarize(rows, sampled)
    models = {m: summarize([x for x in rows if x[0] == m], sampled) for m in PINS}
    common = summarize([x for x in rows if "share_matched" in x[4]], sampled)
    passed = all(pooled["differences"][k]["ci95"][0] > 0 and all(
        v["differences"][k]["point"] > 0 for v in models.values())
        for k in ("craft_minus_share", "craft_minus_always_edit"))
    return dict(pooled=pooled, generators=models, common=common, screen=passed, scales=endpoints,
                draws=4000, groups=55, seed=SEED)


if __name__ == "__main__":
    print(json.dumps(analyze(sys.argv[1:]), sort_keys=True, allow_nan=False, indent=2))
