"""Add the matched external HANNA and Porter–Machery comparisons to the index."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SOURCES = {
    "hanna": ("hbq-hanna-external-qwen-20261216/aggregate.json", "b94e93d3e235073d0ddbecb7cf7b751b4f30df07a90da218f5208532dfda171c"),
    "hanna_overlap": ("hbq-hanna-external-qwen-20261216/split-overlap-v1.json", "f0ab90ac2f893fa63105ce47d5ce2cf056263b814213c536768ccb5ef04959e8"),
    "porter": ("hbq-porter-machery-poetry-imagery-20261216/analysis-v1.json", "aea46e3934162f760ade7a397d0d0c37e9329dc72f166ff3bbcfa4a68aabbfa0"),
}


def load(root, name):
    path, expected = SOURCES[name]
    raw = (root / path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Published aggregate changed: " + path)
    return json.loads(raw)


def verify_pairs(rows, n, keys):
    for row in rows.values():
        if sum(row[key] for key in keys) != n:
            raise ValueError("Pair partition differs")
        if abs(row["credit"] - (row[keys[0]] + row[keys[2]] / 2) / n) > 1e-12:
            raise ValueError("Pair credit differs")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluation-root", required=True, type=Path)
    root = parser.parse_args().evaluation_root.resolve()
    previous = json.loads(subprocess.run(
        [sys.executable, str(root / "competitor-interim-20261214/benchmark_index_v22.py"),
         "--evaluation-root", str(root)], check=True, capture_output=True).stdout)
    if previous["schema"] != "cwr_selected_competitor_index_v22":
        raise ValueError("Prior index differs")
    hanna, overlap, porter = (load(root, name) for name in ("hanna", "hanna_overlap", "porter"))
    if (hanna["planned_balanced_stories"], hanna["exact_prompt_and_story_matches"],
        hanna["matched_prompt_groups"], hanna["all_six_qwen_scores_usable"],
        hanna["complete_two_story_groups"]) != (48, 15, 14, 15, 1):
        raise ValueError("HANNA matched population differs")
    pairs = hanna["composite_all_pairs"]
    if (pairs["planned_pairs"], pairs["strict_pairs"], pairs["human_ties"]) != (105, 104, 1):
        raise ValueError("HANNA pair denominator differs")
    verify_pairs(pairs["methods"], 104, ("agree", "oppose", "tie"))
    if (overlap["matched_story_count"], overlap["matched_prompt_in_training"],
        overlap["matched_prompt_in_fine_tuning"], overlap["matched_exact_story_in_training"],
        overlap["matched_exact_story_in_fine_tuning"]) != (15, 15, 15, 0, 0):
        raise ValueError("External training-overlap counts differ")
    if (porter["planned_poems"], porter["matched_poems"], porter["screen"]) != (10, 10, "failed"):
        raise ValueError("Poetry population or screening outcome differs")
    verify_pairs(porter["methods_common_pairs"], 45, ("agree", "oppose", "tie"))
    for row in porter["methods_common_pairs"].values():
        if (row["strict_pairs"], row["reference_ties"]) != (45, 0):
            raise ValueError("Poetry reference denominator differs")
    result = {
        "schema": "cwr_selected_competitor_index_v23",
        "base_index_v22": previous,
        "hanna_external_qwen": {"source_sha256": SOURCES["hanna"][1], "values": hanna,
                                "split_overlap_sha256": SOURCES["hanna_overlap"][1], "split_overlap": overlap},
        "porter_machery_poetry": {"source_sha256": SOURCES["porter"][1], "values": porter},
        "scope": "Selected source-bound comparisons, not a complete benchmark or pooled leaderboard.",
        "limitations": "Read each source report for exposure, construct differences, missingness, dependence and score-scale limits. The external Qwen output is source-reported and is not canonical CWR.",
    }
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


if __name__ == "__main__":
    main()
