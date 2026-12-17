"""Extend the selected index with pooled and individual-expert playability."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

PINS = {
    "previous": "fcb4c3758d0a82cf438879353d881c07947002f2eba583fc299d2b5f89f0a0d6",
    "pooled": "a1ff6bb300df9cf93e95978f0ccdd022a8e49592b6fe13db7f9941ad689417a7",
    "experts": "afbdcf0b484ad62dc34060f6d441faeb4f3814784ec92a1b247d0cfda4860853",
}

def read(path, pin):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != PINS[pin]:
        raise ValueError("Changed source: " + pin)
    return data

def check_partition(row, n, key):
    if row["agree"] + row["tie"] + row["oppose"] != n:
        raise ValueError("Pair partition differs")
    if not math.isclose(row[key], (row["agree"] + row["tie"] / 2) / n, rel_tol=0, abs_tol=1e-12):
        raise ValueError("Pooled pair credit differs")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--evaluation-root", type=Path, required=True)
    root = p.parse_args().evaluation_root.resolve()
    prev = root / "competitor-interim-20261214/benchmark_index_v29.py"
    read(prev, "previous")
    prior = json.loads(subprocess.run([sys.executable, str(prev), "--evaluation-root", str(root)], capture_output=True, check=True).stdout)
    if prior["schema"] != "cwr_selected_competitor_index_v29":
        raise ValueError("Previous index differs")
    pooled = json.loads(read(root / "ludic-pooled-playability-20261217/aggregate.json", "pooled"))
    experts = json.loads(read(root / "ludic-expert-reliability-20261217/aggregate.json", "experts"))
    if (pooled["planned_cases"], pooled["matched_cases"]) != (72, 62):
        raise ValueError("Matched case coverage differs")
    for part in pooled["partitions"].values():
        for row in part["methods"].values():
            check_partition(row, part["strict_pairs"], "credit")
    if (pooled["partitions"]["pooled"]["strict_pairs"], pooled["partitions"]["same_generator"]["strict_pairs"]) != (1781, 338):
        raise ValueError("Matched pair coverage differs")
    for name, n in (("all_other_experts", 1104), ("same_pair_other_experts", 971)):
        result = experts["results"][name]
        if result["strict_common_slots"] != n:
            raise ValueError("Expert coverage differs")
        for row in result["methods"].values():
            check_partition(row, n, "pooled_credit")
    all_experts = experts["results"]["all_other_experts"]
    if (all_experts["co_rated_pair_slots"], all_experts["individual_expert_ties"], all_experts["contributing_experts"]) != (1425, 321, 24):
        raise ValueError("Expert ties or coverage differ")
    result = {
        "schema": "cwr_selected_competitor_index_v30", "base_index_v29": prior,
        "pooled_ludic_playability": {"source_sha256": PINS["pooled"], "values": pooled},
        "individual_expert_playability": {"source_sha256": PINS["experts"], "values": experts},
        "scope": "Selected source-bound comparisons; these pooled and individual-expert views reuse the same cases as earlier rows.",
        "limits": "Public aggregate arithmetic only; equal-expert credits and intervals cannot be recalculated from pooled counts. Not independent private-input, native-call or provider verification."
    }
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode())

if __name__ == "__main__":
    main()
