"""Add both published Ludic playability comparisons to the selected index."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys


PINS = {
    "previous": "3af8b788b8a59025dd90c9cba704b96294275c2468c5f22b343c2b86b0eda259",
    "initial": "d4b0c6b776498f0d12c97f03afc10b7947753469eb404a5f2b7a19991947848d",
    "followup": "1658d530626e2d7d1b733f4ccb744c6d7dfd3a478682fbc12a2449c44421f471",
}


def read_pinned(path, name):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError("Changed source: " + name)
    return raw


def verify_partition(row, strict, agree, oppose):
    a, t, o = row[agree], row["tie"], row[oppose]
    if a + t + o != strict or not math.isclose(
        row["credit"], (a + t / 2) / strict, rel_tol=0, abs_tol=1e-12
    ):
        raise ValueError("Pair partition or credit differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluation-root", type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    prior_path = root / "competitor-interim-20261214/benchmark_index_v26.py"
    read_pinned(prior_path, "previous")
    prior = json.loads(subprocess.run(
        [sys.executable, str(prior_path), "--evaluation-root", str(root)],
        check=True, capture_output=True,
    ).stdout)
    if prior["schema"] != "cwr_selected_competitor_index_v26":
        raise ValueError("Prior index differs")
    initial = json.loads(read_pinned(root / "ludic-playability-20261216/aggregate.json", "initial"))
    followup = json.loads(read_pinned(root / "hbq-ludic-table-entry-20261216/aggregate.json", "followup"))
    if initial["matched_cases"] != 33 or initial["planned_cases"] != 36:
        raise ValueError("Initial case coverage differs")
    for row in initial["methods"].values():
        verify_partition(row, row["strict_pairs"], "correct", "wrong")
    a = followup["analysis"]
    if (a["common_available_cases"], a["planned_cases"], a["reference_coverage"]) != (
        29, 36, {"eligible": 29, "insufficient_raters": 5, "not_opened": 2}
    ):
        raise ValueError("Follow-up case coverage differs")
    for partition in a["pair_ordering"].values():
        if partition["strict_pairs"] + partition["expert_mean_ties"] != partition["eligible_pairs"]:
            raise ValueError("Expert pair coverage differs")
        for row in partition["methods"].values():
            verify_partition(row, partition["strict_pairs"], "agree", "oppose")
    checks = a["development_screen"]["checks"]
    if a["development_screen"]["status"] != "fail" or any(checks.values()):
        raise ValueError("Follow-up screen differs")
    result = {
        "schema": "cwr_selected_competitor_index_v27",
        "base_index_v26": prior,
        "ludic_initial": {"source_sha256": PINS["initial"], "values": initial},
        "ludic_followup": {"source_sha256": PINS["followup"], "values": followup},
        "scope": "Selected source-bound comparisons; neither a complete benchmark nor a pooled leaderboard.",
        "limitations": (
            "These are two selected same-source development samples, with shared stories and experts "
            "within each sample. The follow-up continuation followed a held failure. "
            "The index checks public aggregate arithmetic, not private records or provider identity."
        ),
    }
    sys.stdout.buffer.write((json.dumps(
        result, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False
    ) + "\n").encode())


if __name__ == "__main__":
    main()
