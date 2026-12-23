"""Bound TTCW pair credit using published totals and the common five-arm subset."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Changed aggregate: {path.name}")
    return json.loads(data, parse_float=Fraction)


def main():
    full = read(HERE.parent / "hbq-sol-ttcw-initial-development-20261026/aggregates.json",
                "160e0a4b402412d11de6aca97852a6c8fe413f3a4015f8ca47d21ee194b13dc5")
    common = read(HERE / "ttcw_matched_direct.json",
                  "f668c0d932f39b9247f3683a24421ef02112482b74b12c911cbcb880c39c5eac")
    direct = full["pairwise_expert_derived_agreement"]
    totals = {name: row["within_plot_expert_derived_pair_agreement"]
              for name, row in full["available_method_results_different_denominators"].items()}
    totals["direct"] = direct["order_averaged_within_plot_agreement"]
    n, k = direct["unordered_pairs"], common["comparable_pairs"]
    if direct["paired_order_complete_pairs"] != n or common["direct_orders"] != 2*k:
        raise ValueError("Incomplete order coverage")
    print("method | shared | other observed | missing | full credit bounds")
    for name, row in totals.items():
        if row["expected_denominator"] != n or row["expert_ties_excluded"]:
            raise ValueError("Different reference denominator")
        observed, points = row["assessed_denominator"], row["matches"]
        shared = Fraction(common["credit"][name]["exact"]) * k
        other, missing = observed - k, n - observed
        if not 0 <= points - shared <= other or missing != row["unassessed"]:
            raise ValueError("Inconsistent subset")
        print(f"{name} | {float(shared):g}/{k} | {float(points-shared):g}/{other} | "
              f"{missing} | {float(points/n):.3f} to {float((points+missing)/n):.3f}")
    flips = common["order_reversals"]
    print("Direct order reversals, shared and other:",
          f"{flips}/{k}", f"{direct['paired_order_opposite_direction_pairs']-flips}/{n-k}")


if __name__ == "__main__":
    main()
