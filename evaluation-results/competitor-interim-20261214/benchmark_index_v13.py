"""Add source-bound CoheSentia alignment and separate repeatability results."""
import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

SOURCES = {
    "alignment": ("hbq-cohesentia-coherence-20261215/aggregate.json", "9b99c0ade33be7de47993ede214777df8b8f0a0b98ae3d2b35a90666d4c2f3d0"),
    "repeatability": ("hbq-cohesentia-repeatability-20261215/aggregate.json", "ff329c8a632068c42835dac918a433502165ac831dc7d750deedd55cbbf9faba"),
}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluation-root", required=True, type=Path)
    root = parser.parse_args().evaluation_root.resolve()
    previous = json.loads(subprocess.run(
        [sys.executable, str(root / "competitor-interim-20261214/benchmark_index_v12.py"),
         "--evaluation-root", str(root)], check=True, capture_output=True).stdout)
    if previous["schema"] != "cwr_selected_competitor_index_v12":
        raise ValueError("Previous index differs")
    data = {}
    for name, (path, expected) in SOURCES.items():
        raw = (root / path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("Source changed: " + path)
        data[name] = json.loads(raw)
    alignment, repeat = data["alignment"], data["repeatability"]
    if alignment["planned_cases"] != 49 or repeat["planned_cases"] != 12 or repeat["completed_cases"] != 12:
        raise ValueError("Case counts differ")
    for measure in alignment["result"].values():
        n, strict = measure["matched_cases"], measure["strict_reference_pairs"]
        if n != 49 or measure["all_pairs"] != n * (n - 1) // 2 or strict + measure["reference_ties"] != measure["all_pairs"]:
            raise ValueError("Alignment pair population differs")
        for method, counts in measure["counts"].items():
            correct, tied, wrong = counts.get("correct", 0), counts.get("tie", 0), counts.get("wrong", 0)
            if correct + tied + wrong != strict or not math.isclose(float(Fraction(2*correct+tied, 2*strict)), measure["pair_credit"][method], abs_tol=1e-12):
                raise ValueError("Alignment pair credits differ: " + method)
        if any(x["n"] != n for x in measure["distribution"].values()):
            raise ValueError("Alignment distribution coverage differs")
    n = repeat["completed_cases"]
    if repeat["leaf_positions"] != n * 7 or sum(repeat["leaf_state_transitions"].values()) != repeat["leaf_positions"]:
        raise ValueError("Repeat leaf population differs")
    if sum(value for transition, value in repeat["leaf_state_transitions"].items() if transition.split("->")[0] == transition.split("->")[1]) != repeat["identical_leaf_states"]:
        raise ValueError("Repeat leaf agreement differs")
    for method, row in repeat["methods"].items():
        if row["matched_cases"] != n or sum(row["pair_order_changes"].values()) != n*(n-1)//2:
            raise ValueError("Repeat pair population differs: " + method)
    if sum(s["cases"] for s in repeat["strata"].values()) != n or sum(s["identical_leaf_states"] for s in repeat["strata"].values()) != repeat["identical_leaf_states"]:
        raise ValueError("Repeat strata differ")
    out = {"schema": "cwr_selected_competitor_index_v13", "base_index_v12": previous,
           "additional_sources": {name: {"path": path, "sha256": pin} for name, (path, pin) in SOURCES.items()},
           "cohesentia_alignment": alignment, "cohesentia_repeatability": repeat,
           "scope": "Selected source-bound comparisons; repeatability is a selected subset, not an independent cohort or pooled benchmark."}
    sys.stdout.buffer.write((json.dumps(out, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())

if __name__ == "__main__":
    main()
