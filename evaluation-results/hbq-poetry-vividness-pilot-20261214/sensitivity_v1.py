"""Poem-level sensitivity of the previously published matched vividness pilot.

Reads the retained prediction freeze and previously opened reader projection;
emits aggregate results only. Bootstrap resamples poems, not overlapping pairs.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import argparse
import hashlib
import json
import random
import runpy

PINNED_ANALYSIS = "3436a0c501998b1ff326eff213a1ef08556b54bdb539850ea56010ea385b9d82"
PINNED_FREEZE = "646e829745bd43029c4baa0c2002ae29caf43da53363a3a7b164300e8b551fd8"
PINNED_AGGREGATE = "9bb058ad35b679c805801cc3d35d808a34df183f4dee1f66ae5e978aa4b29b95"


def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Source pin changed: " + path.name)
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private_study_root", type=Path)
    args = parser.parse_args()
    ROOT = args.private_study_root.resolve(strict=True)
    read(ROOT / "analysis_vividness.py", PINNED_ANALYSIS)
    api = runpy.run_path(str(ROOT / "analysis_vividness.py"))
    frozen = api["load"](ROOT / "analysis-predictions.private.json", PINNED_FREEZE)
    prior = api["load"](ROOT / "analysis-aggregate.json", PINNED_AGGREGATE)
    manifest = api["plan"]()
    cases = manifest["cases"]
    expected = [row["case"] for row in cases]
    if [row["case"] for row in frozen["cases"]] != expected or len(expected) != 11:
        raise ValueError("Frozen sample differs")
    ref = manifest["human_reference_for_later_analysis"]
    source = api["load"](ROOT.parent / ref["path_from_visualization_root"], ref["sha256"], exact_numbers=True)
    ids = [row["private_reference_id"] for row in cases]
    imagery = [row for row in source["aggregates"] if row["dimension"] == ref["dimension"]]
    if source["cohort"] != ids or [row["item_id"] for row in imagery] != ids:
        raise ValueError("Reference cohort differs")
    predictions = {row["case"]: row["values"] for row in frozen["cases"]}
    refs = {case: row["mean"] for case, row in zip(expected, imagery)}
    if len(refs) != 11 or any(x is None for x in refs.values()):
        raise ValueError("Incomplete references")

    def points(sample):
        total = Counter()
        for i, j in combinations(sample, 2):
            if refs[i] == refs[j]:
                continue
            total["pairs"] += 1
            for method in ("ordinal", "direct", "image_domain"):
                a, b = Fraction(predictions[i][method]), Fraction(predictions[j][method])
                sign = (a - b) * (refs[i] - refs[j])
                total[method] += 2 if sign > 0 else 1 if sign == 0 else 0
        if not total["pairs"]:
            return None
        return {m: Fraction(total[m], 2 * total["pairs"]) for m in ("ordinal", "direct", "image_domain")}

    full = points(expected)
    for method in full:
        if str(full[method]) != prior["methods_on_common_new_arm_pairs"][method]["mean_credit_exact"]:
            raise ValueError("Does not reproduce published aggregate")
    loo = [points(expected[:i] + expected[i + 1:]) for i in range(11)]
    rng = random.Random(20261214)
    draws = []
    for _ in range(10000):
        result = points([rng.choice(expected) for _ in expected])
        if result is not None:
            draws.append(result["ordinal"] - result["direct"])
    draws.sort()
    diffs = [x["ordinal"] - x["direct"] for x in loo]
    result = {
        "policy": "poetry_vividness_poem_level_sensitivity_v1",
        "source_freeze_sha256": PINNED_FREEZE,
        "source_reference_sha256": ref["sha256"],
        "source_aggregate_sha256": PINNED_AGGREGATE,
        "poems": 11,
        "full_pairs": 55,
        "ordinal_minus_direct_exact": str(full["ordinal"] - full["direct"]),
        "leave_one_poem_out": {"runs": len(diffs), "pairs_per_run": 45,
            "min_exact": str(min(diffs)), "max_exact": str(max(diffs)),
            "positive": sum(x > 0 for x in diffs), "zero": sum(x == 0 for x in diffs),
            "negative": sum(x < 0 for x in diffs), "at_least_005": sum(x >= Fraction(1, 20) for x in diffs)},
        "poem_bootstrap": {"seed": 20261214, "requested_draws": 10000,
            "valid_draws": len(draws), "interval_method": "sorted zero-based indices 249 and 9749 when 10000 valid draws",
            "lower": float(draws[int(0.025 * (len(draws) - 1))]),
            "upper": float(draws[int(0.975 * (len(draws) - 1))])},
        "limitations": ["Post-hoc, previously exposed 11-poem development sample, not independent confirmation.",
            "Bootstrap resamples poems, conditions on the observed shared reader means, and does not estimate reader or population uncertainty.",
            "Ordinal and direct conditions differ in prompt, evidence requirements and scale resolution."],
    }
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
