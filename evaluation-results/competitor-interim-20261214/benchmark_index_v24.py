"""Include the matched Chiang–Lee cohesion study in the selected index."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SOURCE_SHA256 = "ab675a84d69f1ecdbe677a634ff1ff6a4619979e4c15b3b7a15328b7265d9c0e"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluation-root", required=True, type=Path)
    root = parser.parse_args().evaluation_root.resolve()
    previous = json.loads(subprocess.run(
        [sys.executable, str(root / "competitor-interim-20261214/benchmark_index_v23.py"),
         "--evaluation-root", str(root)], check=True, capture_output=True).stdout)
    if previous["schema"] != "cwr_selected_competitor_index_v23":
        raise ValueError("Prior index differs")
    raw = (root / "hbq-chiang-lee-cohesion-20261216/aggregate-v1.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Cohesion aggregate differs")
    source = json.loads(raw)
    if (source["planned_pairs"], source["strict_common_pairs"], source["human_ties"],
        source["missing_pairs"], source["preliminary_screen_passed"]) != (24, 20, 4, 0, False):
        raise ValueError("Cohesion population or screen differs")
    for row in source["methods"].values():
        if sum(row[k] for k in ("agree", "oppose", "tie")) != 20:
            raise ValueError("Cohesion pair partition differs")
        if abs(row["credit"] - (row["agree"] + row["tie"] / 2) / 20) > 1e-12:
            raise ValueError("Cohesion pair credit differs")
    result = {
        "schema": "cwr_selected_competitor_index_v24",
        "base_index_v23": previous,
        "chiang_lee_cohesion": {
            "source_sha256": SOURCE_SHA256,
            "values": source,
            "post_hoc_composition": "All 24 pairs compared source-labeled human and generated texts.",
        },
        "scope": "Selected source-bound comparisons, not a complete benchmark or pooled leaderboard.",
        "limitations": "Refer to each report for dependence, source and model exposure, construct differences, coverage, and score-scale limits.",
    }
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


if __name__ == "__main__":
    main()
