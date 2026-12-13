"""Bound IDEST missing-case effects using the public counts, without case data."""
import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import comb
from pathlib import Path

COUNTS_SHA256 = "005f7409452790f0a8280f7b455be4d1088493d203ba8d35aa473b2bf4f2824b"
PUBLICATION = "77192c8dab622f89db448d12942bc7365db88973"


def outer(delta, observed, ks):
    """Endpoints over allowed counts, relaxing dependence between new pairs."""
    if observed <= 0 or abs(delta) > observed or not ks or min(ks) < 0:
        raise ValueError("Invalid paired credit total or strict denominator")
    return (min(Fraction(delta - k, observed + k) for k in ks),
            max(Fraction(delta + k, observed + k) for k in ks))


def measure(v):
    return {"exact": str(v), "percentage_points": round(100 * float(v), 8)}


def analyze(raw):
    if sha256(raw).hexdigest() != COUNTS_SHA256:
        raise ValueError("Expected the exact published IDEST aggregate counts")
    data = json.loads(raw)
    count = data["counts"]
    planned = comb(count["planned_cases"], 2)
    observed = comb(count["common_cases"], 2) - count["reference_ties"]
    unavailable = planned - comb(count["common_cases"], 2)
    if (planned, observed, unavailable, count["reference_ties"]) != (276, 251, 23, 2):
        raise ValueError("Published pair geometry differs")

    credit = {}
    for method, m in data["methods"].items():
        if any(type(m[k]) is not int or m[k] < 0 for k in ("matches", "ties", "opposite")):
            raise ValueError("Invalid published counts")
        if sum(m[k] for k in ("matches", "ties", "opposite")) != observed:
            raise ValueError("Published method denominator differs")
        credit[method] = Fraction(2 * m["matches"] + m["ties"], 2)

    # A held story with a single scalar reference can tie one observed
    # reference class only. Since the observed set contains two tied
    # pairs in total, any class contains at most two stories.
    relaxed_ks = tuple(range(unavailable + 1))
    scalar_reference_ks = tuple(range(unavailable - 2, unavailable + 1))
    comparison = {}
    for other in ("direct", "inverse_length"):
        delta = credit["cwr"] - credit[other]
        out = outer(delta, observed, relaxed_ks)
        if out != outer(delta, observed, scalar_reference_ks):
            raise ValueError("Full relaxed and scalar-reference extrema unexpectedly differ")
        comparison["cwr_minus_" + other] = {
            "observed_credit_difference": str(delta),
            "observed_paired_gap": measure(delta / observed),
            "full_planned_panel_outer_bounds": [measure(v) for v in out],
            "conditional_outer_bounds": {
                str(k): [measure(v) for v in outer(delta, observed, (k,))]
                for k in scalar_reference_ks},
        }
    return {"policy": "idest_missing_case_gap_outer_bounds_v1",
            "source_counts_sha256": COUNTS_SHA256, "source_publication_commit": PUBLICATION,
            "planned_cases": count["planned_cases"], "planned_pairs": planned,
            "observed_strict_pairs": observed, "observed_reference_ties_excluded": count["reference_ties"],
            "unavailable_pairs": unavailable,
            "full_strict_denominator_relaxed": [observed, observed + unavailable],
            "full_strict_denominator_with_one_scalar_reference": [
                observed + min(scalar_reference_ks), observed + unavailable],
            "observed_total_credits": {method: str(v) for method, v in credit.items()},
            "comparison": comparison,
            "limits": ["New method credits are allowed to vary independently by pair. These are outer bounds, not coherent score attainability.",
                       "No held score or reader rating was imputed or accessed; case remains missing.",
                       "Descriptive translated-story development panel; overlapping pairs do not justify confidence intervals or population inference."]}


def self_check():
    # Independently enumerate pairs in doubled credits; None denotes
    # a reference tie. Integer states 0..2 for each method give all
    # half-credit outcomes. Include sign and denominator extremes.
    options = [None, *[(a, b) for a in range(3) for b in range(3)]]
    for n in (1, 4):
        for d2 in range(-2*n, 2*n+1):
            for missing in range(4):
                assignments = list(product(options, repeat=missing))
                for minimum_strict in {0, missing}:
                    obtained = []
                    for a in assignments:
                        strict = [p for p in a if p is not None]
                        if len(strict) >= minimum_strict:
                            obtained.append(Fraction(d2 + sum(x-y for x,y in strict), 2*(n + len(strict))))
                    expected = (min(obtained), max(obtained))
                    if expected != outer(Fraction(d2, 2), n, tuple(range(minimum_strict, missing+1))):
                        raise AssertionError("Closed form differs from exhaustive invented outcomes")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("counts", type=Path, nargs="?")
    p.add_argument("--output", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.check:
        self_check()
        print("Exact bounds matched independent exhaustive invented outcomes, including reference ties.")
    if a.counts is not None and a.output is not None:
        out = analyze(a.counts.read_bytes())
        out["reproducer_sha256"] = sha256(Path(__file__).read_bytes()).hexdigest()
        raw = (json.dumps(out, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
        with a.output.open("xb") as f:
            f.write(raw)
        print(sha256(raw).hexdigest())
    elif not a.check or a.counts is not None or a.output is not None:
        p.error("Supply the published counts and --output, or use --check alone")


if __name__ == "__main__":
    main()
