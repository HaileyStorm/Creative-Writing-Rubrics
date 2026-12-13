"""Project public score-distribution summaries from the pinned private freeze.

Usage: python project.py /path/to/predictions-freeze-3956.private.json > aggregate.json
The private freeze is not included in the public release.
"""
import hashlib
import json
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

PIN = "aa8b9ee3d327658a1cad22c50e0be29245b1f9dd221fe0e05cecda092435b7af"
AXES = ("interestingness", "storyness", "fluency", "consistency", "clarity", "meaning")


def stats(values):
    counts = Counter(values)
    n = len(values)
    return {"n": n, "distinct_scores": len(counts),
            "tied_pairs": sum(v * (v - 1) // 2 for v in counts.values()),
            "all_pairs": n * (n - 1) // 2}


def main():
    if len(sys.argv) != 2:
        raise ValueError("Supply the original private prediction freeze")
    raw = Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("Prediction freeze hash differs")
    data = json.loads(raw, parse_float=Decimal)
    cases = data["cases"]
    if len(cases) != 12 or len({c["source_id"] for c in cases}) != 12:
        raise ValueError("Expected 12 distinct selected cases")
    cwr, direct = [], {a: [] for a in AXES}
    for case in cases:
        c, d = case["cwr"], case["direct"]
        if c["state"] != "admitted" or c["status"] != "SCORED" or c["hard_gate_status"] != "VALID":
            raise ValueError("Invalid or missing CWR score")
        value = Decimal(c["value"])
        if not value.is_finite() or not 0 <= value <= 100:
            raise ValueError("CWR value outside range")
        cwr.append(value)
        if d["state"] != "admitted" or set(d["scores"]) != set(AXES):
            raise ValueError("Incomplete direct score")
        for axis in AXES:
            value = d["scores"][axis]
            if type(value) is not int or not 1 <= value <= 5:
                raise ValueError("Direct value outside scale")
            direct[axis].append(value)
    result = {"policy": "shared_character_public_scalar_distribution_v1",
              "input_sha256": PIN, "planned_cases": 12,
              "cwr_0_to_100": {**stats(cwr),
                               "at_or_below_10": sum(v <= 10 for v in cwr),
                               "at_or_above_90": sum(v >= 90 for v in cwr)},
              "direct_1_to_5": {axis: stats(values) for axis, values in direct.items()}}
    sys.stdout.buffer.write((json.dumps(result, indent=2, sort_keys=True) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
