"""Produce an aggregate-only projection of the completed Ludic tie-break analysis."""

import argparse
import json
import math
from fractions import Fraction
from hashlib import sha256
from pathlib import Path


SOURCE_SHA256 = "fe43b340a36878eed411dd17e7f9cdf1ec140217b9cc0afeb10adf6d29823abf"
PLAN_SHA256 = "5a2994eb0c09543938433a2c55b6a9aa8f13208ce2652eaee32286122a00267c"
SECONDARIES = ("cwr", "lpi", "words")
COMPARATORS = ("direct", "direct_then_lpi", "direct_then_words")
OUTCOMES = ("agree", "tie", "oppose")
COHORTS = ("first", "second", "third")
VIEWS = ("pooled", "same_generator", "different_generator", "within_cohort", "across_cohorts") + tuple(
    cohort + suffix for cohort in COHORTS for suffix in ("", "_same_generator", "_different_generator")
)


def count(value):
    if type(value) is not int or value < 0:
        raise ValueError("Expected a nonnegative integer count")
    return value


def credit(partition, denominator):
    if sum(partition.values()) != denominator:
        raise ValueError("Outcome counts do not sum to the denominator")
    return Fraction(2 * partition["agree"] + partition["tie"], 2 * denominator) if denominator else None


def outcomes(record, n):
    result = {key: count(record[key]) for key in OUTCOMES}
    value = credit(result, n)
    exact = str(value) if value is not None else None
    if record["credit_fraction"] != exact:
        raise ValueError("Retained credit differs from the recomputed value")
    return {**result, "credit_fraction": exact, "credit": float(value) if value is not None else None}


def project_partition(record):
    n = count(record["strict_pairs"])
    direct = outcomes(record["methods"]["direct"], n)
    n_tied = count(record["direct_tied_subset"]["pairs"])
    if n_tied != direct["tie"]:
        raise ValueError("Direct-tied denominator differs")
    methods, secondary_outcomes, changes = {"direct": direct}, {}, {}
    for name in SECONDARIES:
        tied = outcomes(record["direct_tied_subset"]["secondaries"][name], n_tied)
        full = outcomes(record["methods"][f"direct_then_{name}"], n)
        expected = {"agree": direct["agree"] + tied["agree"], "tie": tied["tie"],
                    "oppose": direct["oppose"] + tied["oppose"]}
        if any(full[key] != expected[key] for key in OUTCOMES):
            raise ValueError("Combined outcome differs from direct plus tie-break counts")
        delta = Fraction(tied["agree"] - tied["oppose"], 2 * n) if n else None
        exact = str(delta) if delta is not None else None
        if record["direct_first_minus_direct"][name]["fraction"] != exact:
            raise ValueError("Change in full-denominator credit differs")
        changes[name] = {"fraction": exact, "value": float(delta) if delta is not None else None}
        methods[f"direct_then_{name}"] = full
        secondary_outcomes[name] = tied
    return {"strict_pairs": n, "reference_ties": count(record["reference_ties"]), "methods": methods,
            "direct_tied_subset": {"pairs": n_tied, "secondaries": secondary_outcomes},
            "direct_first_minus_direct": changes}


def project_bootstrap(source):
    expected_draws = 2_000
    if (source["draws"], source["seed"], source["unit"]) != (
            expected_draws, 20261217, "case within cohort and generator; fixed expert means"):
        raise ValueError("Bootstrap metadata differs")
    by_view = {}
    for view in ("pooled", "same_generator"):
        by_view[view] = {}
        for name in COMPARATORS:
            record = source["direct_then_cwr_minus_comparator"][view][name]
            valid = count(record["valid_draws"])
            low, high = record["interval95"]
            if not (0 < valid <= expected_draws and all(type(x) in (int, float) and math.isfinite(x)
                    for x in (low, high)) and -1 <= low <= high <= 1):
                raise ValueError("Invalid retained interval")
            by_view[view][name] = {"valid_draws": valid, "interval95": [low, high]}
    return {"seed": 20261217, "draws": expected_draws,
            "unit": "case within cohort and generator; fixed expert means",
            "direct_then_cwr_minus_comparator": by_view}


def project(raw):
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Retained source aggregate hash differs")
    source = json.loads(raw)
    if (source["policy"], source["plan_sha256"], source["planned_cases"], source["matched_cases"]) != (
            "ludic_direct_first_retrospective_tie_break_v1", PLAN_SHA256, 120, 105):
        raise ValueError("Study identity differs")
    cohort_sizes = {name: count(source["cohort_sizes"][name]) for name in COHORTS}
    if tuple(cohort_sizes.values()) != (33, 29, 43) or set(source["partitions"]) != set(VIEWS):
        raise ValueError("Cohort or view coverage differs")
    parts = {view: project_partition(source["partitions"][view]) for view in VIEWS}
    if (parts["pooled"]["strict_pairs"], parts["same_generator"]["strict_pairs"]) != (5170, 994):
        raise ValueError("Matched pair denominators differ")
    primary = parts["same_generator"]["methods"]
    cwr = Fraction(primary["direct_then_cwr"]["credit_fraction"])
    checks = {
        "gain_vs_direct_at_least_0.02": cwr - Fraction(primary["direct"]["credit_fraction"]) >= Fraction(1, 50),
        "at_least_direct_then_lpi": cwr >= Fraction(primary["direct_then_lpi"]["credit_fraction"]),
        "at_least_direct_then_words": cwr >= Fraction(primary["direct_then_words"]["credit_fraction"]),
    }
    screen = {"passed": all(checks.values()), "checks": checks}
    if screen != source["same_generator_screen"]:
        raise ValueError("Retained screen differs")
    return {"policy": "ludic_direct_first_tie_break_public_aggregate_v1",
            "retained_aggregate_sha256": SOURCE_SHA256, "retrospective_plan_sha256": PLAN_SHA256,
            "planned_cases": 120, "matched_cases": 105, "cohort_sizes": cohort_sizes,
            "partitions": parts, "same_generator_screen": screen, "bootstrap": project_bootstrap(source["bootstrap"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retained_aggregate", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = project(args.retained_aggregate.read_bytes())
    encoded = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as out:
        out.write(encoded)
    print(sha256(encoded).hexdigest())


if __name__ == "__main__":
    main()
