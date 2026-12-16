"""Recount fixed TTCW expert comparisons within generators, with rank adjustment."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import random

FEATURES_SHA = "4c68971294cdac2696cd39e4161c7cf02e764fe1741978661966aafd264aecf8"
GENERATOR_SHA = "917522aedc84c045ae01fef9dcf3bb36a0f016c3449187f89dcc64c570141442"


def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("input hash mismatch")
    return json.loads(raw)


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        for k in order[i:j]:
            result[k] = (i + 1 + j) / 2
        i = j
    return result


def corr(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    xx, yy = [a-mx for a in x], [b-my for b in y]
    den = math.sqrt(sum(a*a for a in xx) * sum(b*b for b in yy))
    return None if den == 0 else sum(a*b for a, b in zip(xx, yy)) / den


def residual(x, z):
    mx, mz = sum(x)/len(x), sum(z)/len(z)
    denom = sum((v-mz)**2 for v in z)
    if not denom:
        raise ValueError("constant adjustment")
    beta = sum((a-mx)*(b-mz) for a, b in zip(x, z))/denom
    return [a-mx-beta*(b-mz) for a, b in zip(x, z)]


def interval(values):
    values.sort()
    def quantile(q):
        index = (len(values)-1)*q
        low = int(index)
        high = min(low+1, len(values)-1)
        return values[low] + (values[high]-values[low])*(index-low)
    return [quantile(0.025), quantile(0.975)] if values else None


def bootstrap(rows, seed):
    # Plots, rather than pairs, are resampled to retain same-plot dependence.
    groups = {}
    for r in rows:
        groups.setdefault(r["plot"], []).append(r)
    clusters = list(groups.values())
    rng = random.Random(seed)
    raw, partial = [], []
    for _ in range(2000):
        sample = [r for _ in clusters for r in rng.choice(clusters)]
        y, z = ranks([r["expert"] for r in sample]), ranks([r["length"] for r in sample])
        c, t = ranks([r["cwr"] for r in sample]), ranks([r["ttr"] for r in sample])
        cr, tr = corr(c, y), corr(t, y)
        if cr is not None and tr is not None:
            raw.append(tr-cr)
        try:
            cr, tr = corr(residual(c,z),residual(y,z)), corr(residual(t,z),residual(y,z))
        except ValueError:
            continue
        if cr is not None and tr is not None:
            partial.append(tr-cr)
    return {"resampling_unit": "plot", "clusters": len(clusters), "draws": 2000, "seed": seed,
            "raw_difference_interval": interval(raw), "raw_valid_draws": len(raw),
            "adjusted_difference_interval": interval(partial), "adjusted_valid_draws": len(partial)}


def summarize(rows, seed):
    target = [r["expert"] for r in rows]
    tr, lr = ranks(target), ranks([r["length"] for r in rows])
    methods = {}
    for name in ("cwr", "ttr", "length"):
        vals = [r[name] for r in rows]
        vr = ranks(vals)
        counts = Counter()
        for a, b in combinations(rows, 2):
            h = (a["expert"] > b["expert"]) - (a["expert"] < b["expert"])
            if not h:
                counts["reference_ties"] += 1
                continue
            v = (a[name] > b[name]) - (a[name] < b[name])
            counts["agree" if v == h else "tie" if v == 0 else "oppose"] += 1
        a, t, o = (counts[k] for k in ("agree", "tie", "oppose"))
        methods[name] = {"spearman": corr(vr, tr), "agree": a, "prediction_ties": t,
                         "oppose": o, "strict_reference_pairs": a+t+o,
                         "reference_ties": counts["reference_ties"],
                         "half_tie_credit": float(Fraction(2*a+t, 2*(a+t+o)))}
        if name != "length":
            methods[name]["partial_spearman_given_length_rank"] = corr(residual(vr, lr), residual(tr, lr))
    return {"cases": len(rows), "methods": methods, "ttr_minus_cwr_plot_bootstrap": bootstrap(rows, seed)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--retention-checkout", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    features = read(a.retention_checkout / "ttcw-controls437/private-features.json", FEATURES_SHA)
    metadata = read(a.retention_checkout / "ttcw-within-generator1526/freeze.json", GENERATOR_SHA)
    selected = features["cohort_membership"]["all_five_28"]
    if len(selected) != 28 or len(set(selected)) != 28 or selected != metadata["cohorts"]["all_five_28"]:
        raise ValueError("fixed cohort differs")
    raw = {r["story_id"]: r for r in features["features_and_existing_targets"]}
    meta = {r["id"]: r for r in metadata["generator_metadata"]}
    if len(raw) != len(features["features_and_existing_targets"]) or len(meta) != len(metadata["generator_metadata"]):
        raise ValueError("duplicate identifiers")
    rows = []
    for ident in selected:
        r, m = raw[ident], meta[ident]
        if r["plot"] != m["plot"]:
            raise ValueError("plot mismatch")
        t = r["TTR_rational"]
        rows.append({"generator": m["generator"], "plot": m["plot"],
                     "expert": Fraction(str(r["expert_mean"])), "cwr": Fraction(str(r["saved_scores"]["hbq"])),
                     "ttr": Fraction(t["numerator"], t["denominator"]), "length": r["lexical_token_count"]})
    groups = {g: [r for r in rows if r["generator"] == g] for g in metadata["generator_order"]}
    if sorted(map(len, groups.values())) != [8, 10, 10] or sum(map(len, groups.values())) != 28:
        raise ValueError("unexpected generator membership")
    if any(len({r["plot"] for r in group}) != len(group) for group in groups.values()):
        raise ValueError("repeated plot within generator")
    result = {"policy": "posthoc_ttcw_generator_lexical_v1", "planned": 36, "available": 28,
              "features_sha256": FEATURES_SHA, "generator_sha256": GENERATOR_SHA,
              "pooled": summarize(rows, 20261216),
              "generators": {k: summarize(v, 20261217+i) for i, (k,v) in enumerate(groups.items())},
              "limitations": ["previously exposed selected development panel", "one story per generator and plot",
                              "within-generator comparisons span plots", "rank adjustment is linear and noncausal",
                              "not independent confirmation"]}
    with a.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    main()
