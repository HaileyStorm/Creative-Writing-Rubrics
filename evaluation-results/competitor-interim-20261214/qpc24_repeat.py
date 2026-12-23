"""Bound repeat transitions from public four-state margins, without manuscript data."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[1] /
          "hbq-qpc24-two-pass-product-confirmation-v5-public-result-v1/aggregate.v1.json")
PIN = "189444cc0bd32a7bd90a7744a0a017e7ff71e266d0bf13bab455495f7dfd59da"
STATES = ("YES", "NO", "CANNOT_ASSESS", "NOT_APPLICABLE")


def bounds(first, second, changes):
    """Enumerate feasible diagonal counts, then the two kinds of within-block changes."""
    a, b = [[row[s] for s in STATES] for row in (first, second)]
    same = sum(a) - changes
    # A state can lose at most 'changes' observations between passes.
    limits = [range(max(0, max(x, y)-changes), min(x, y)+1) for x, y in zip(a, b)]
    outcomes = set()
    for yes, no, ca in product(*limits[:3]):
        na = same - yes - no - ca
        if na not in limits[3]:
            continue
        diag = (yes, no, ca, na)
        rows = [x-d for x, d in zip(a, diag)]
        cols = [x-d for x, d in zip(b, diag)]
        # After removing within-block flows, each remaining 2x2 block
        # connects all of its rows to all columns of the opposite block.
        # Nonnegative integer margins with matching totals always suffice.
        max_flip = min(rows[0], cols[1]) + min(rows[1], cols[0])
        max_other = min(rows[2], cols[3]) + min(rows[3], cols[2])
        for flips in range(max_flip+1):
            other = sum(rows[2:]) - sum(cols[:2]) + flips
            if 0 <= other <= max_other:
                outcomes.add((yes+no, no, flips, changes-flips-other, other))
    return {name: [min(values), max(values)] for name, values in zip(
        ("same_assessed", "same_no", "yes_no_flips", "assessment_switch", "ca_na_switch"),
        zip(*outcomes), strict=True)}


def main():
    raw = SOURCE.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Unexpected historical aggregate")
    data = json.loads(raw)
    results = {}
    for name, repeat in data["within_artifact_two_pass_agreement"].items():
        first, second = [r["verdict_counts"] for r in data["complete_pass_state_counts"]
                         if r["artifact"] == name]
        results[name] = dict(repeat, **bounds(first, second, repeat["different"]))
    for name, first in data["representative_pass_cross_artifact_differences"].items():
        stable = data["stable_two_pass_cross_artifact_differences"][name]
        results[name] = {"stable_differences": stable["different"],
                         "excluded_differences": first["different"] - stable["different"],
                         "excluded_matches": first["same"] - (stable["common_stable_leaves"] - stable["different"])}
    print(json.dumps(results, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
