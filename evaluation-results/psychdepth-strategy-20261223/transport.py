"""Apply fixed PsychDepth scale fits to Dryad DEV30 and separate P2 repeat drift."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import re
import sys

import numpy as np
from calibration import FACETS, fit, mean, panel, prior

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hbq-dryad-sol-dev30-development-20261023"))
from transfer import PINS, checked
from analysis import PRIMARY, fraction

METHODS = ("mean", "median", "midpoint", "words", "cwr", "balanced", "pooled")
P2 = "e3f0835d840e09d699dce4c1b4d38555fcdd3fee2d87ebe15f258c7e26d82606"


def dryad(replay, root):
    saved = json.loads(checked(replay, PINS["replay"]))
    dev = {r["pass_id"]:r for r in saved["endpoint_sol_rows"] if r["partition"] == "DEV"}
    rows = json.loads(checked(root/"dryad-sol-dev30-328/private-panel.json", PINS["panel"]))
    base = root/"dryad-matched416"
    manifest = json.loads(checked(base/"manifest.json", PINS["manifest"]))
    stories = {r["original_pass_id"]:r for r in manifest["scientific_condition"]["cohort"]}
    if len(rows)!=30 or set(dev)!=set(stories) or len(dev)!=30 or set(dev)!={r["pass_id"] for r in rows}:
        raise ValueError("Changed DEV panel")
    tests = []
    for row in rows:
        r = dev[row["pass_id"]]
        if r["original_opaque_story_id"]!=row["opaque_story_id"] or r["score"]!=row["score"]:
            raise ValueError("Story mismatch")
        bank = {q["question_id"]:q["verdict"] for q in r["canonical_verdicts"]}
        parts = []
        for module, keys in FACETS.items():
            states = Counter(bank[module+"."+k] for k in keys)
            parts.append((states["YES"], states["YES"] + states["NO"]))
        story = stories[row["pass_id"]]
        text = checked(base/"inputs"/(story["id"]+".txt"), story["source_sha256"])
        tests.append(dict(words=len(re.findall(r"\w+", text.decode("utf8").casefold())),
                          cwr=F(str(r["score"])), balanced=mean(F(y,n) for y,n in parts),
                          pooled=F(sum(y for y,n in parts), sum(n for y,n in parts))))
    return tests, {k:[fraction(r["axis_means"][k]) for r in rows] for k in PRIMARY}


def repeat_drift(training):
    path = HERE.parent / "hbq-p2-repeatability-pooled-20261115/facet-repeat.json"
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if prior.sha256(raw).hexdigest()!=P2:
        raise ValueError("Changed P2 source")
    methods = json.loads(raw)["methods"]
    out = {}
    for key in ("cwr", "pooled", "balanced"):
        m = methods["full" if key=="cwr" else key]
        limits, _ = fit(training, [{key:0}, {key:100 if key=="cwr" else 1}], key)
        if not 1 < limits[0] < limits[1] < 5:
            raise ValueError("Cannot infer exact drift from aggregates with clipping or flat mapping")
        factor = float(limits[1]-limits[0])*2/100
        out[key] = dict(mean=factor*m["mean_absolute_points"], maximum=factor*m["maximum_absolute_points"],
                        ranks=m["ranks"], unchanged=m["unchanged"])
    return out


def interval(draws):
    return [float(draws[0]), *np.percentile(draws[1:], [2.5,97.5]).tolist()]


def analyze(visual, replay, root):
    training = panel(visual)
    for group in training:
        for row in group:
            row["target"] = mean(row["labels"])
    test, targets = dryad(replay, root)
    mapped = {k:[2*v-1 for v in fit(training, test, k)[0]] if k!="midpoint" else [F(5)]*30
              for k in METHODS}
    rng = np.random.default_rng(5457)
    weights = np.vstack([np.ones(30,dtype=int), rng.multinomial(30, np.full(30,1/30), 10000)])
    out = {}
    for k,x in mapped.items():
        out[k] = dict(distinct=len(set(x)), ties=sum(a==b for a,b in combinations(x,2)),
                      floor=x.count(1), ceiling=x.count(9), mapped_mean=float(mean(x)))
    for axis, y in targets.items():
        errors = {}
        # Pairwise gap error is invariant to a global shift of either scale.
        i,j = np.triu_indices(30,1)
        pairs = weights[:,i]*weights[:,j]
        gap_errors = {}
        denom = pairs.sum(axis=1)
        if not denom.all():
            raise ValueError("Undefined pair resample")
        for k,x in mapped.items():
            delta = np.array([float(a-b) for a,b in zip(x,y,strict=True)])
            errors[k] = weights @ np.abs(delta) / 30
            gap_errors[k] = (pairs @ np.abs(delta[i]-delta[j])) / denom
            out[k][axis] = dict(mae=interval(errors[k]), bias=float(delta.mean()),
                                mse=float((delta**2).mean()), gap_mae=interval(gap_errors[k]))
        for k in METHODS:
            out[k][axis]["pooled_minus"] = interval(errors["pooled"]-errors[k])
            out[k][axis]["pooled_minus_gap_mae"] = interval(gap_errors["pooled"]-gap_errors[k])
            diff = [abs(a-c)-abs(b-c) for a,b,c in zip(mapped[k],mapped["pooled"],y,strict=True)]
            out[k][axis]["closer_than_pooled"] = sum(v<0 for v in diff)
            out[k][axis]["same_error"] = diff.count(0)
    return dict(source=PINS, p2_drift=repeat_drift(training), dryad=out, numpy=np.__version__,
                draws=10000, seed=5457, stories=30, train_stories=51, train_premises=10)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])), sort_keys=True, indent=2, allow_nan=False))
