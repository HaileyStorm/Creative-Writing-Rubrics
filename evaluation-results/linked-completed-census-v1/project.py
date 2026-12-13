"""Project a pinned private partial census to aggregate-only JSON."""

import argparse
import hashlib
import json
from pathlib import Path

SOURCE_SHA256 = "800f6e4f6f34175d4e6f505d4f300a51be77a2ed96bbf00f2894d5738e12312a"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="retained private census JSON")
    args = parser.parse_args()
    raw = args.source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("private census does not match the recorded source")
    source = json.loads(raw)
    counts = source["completed_counts"]
    result = {
        "policy": "partial_completed_census_aggregate_v1",
        "recorded_completed_positions": counts["recorded_positions"],
        "completed_positions_by_study": counts["positions_by_study"],
        "criterion_occurrences": counts["criterion_occurrences"],
        "distinct_criterion_ids": counts["distinct_criterion_ids"],
        "distinct_prompt_hashes": counts["distinct_prompt_hashes"],
        "separately_recorded_held_positions": source["held_count"],
    }
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
