"""Summarize saved Deep-speare predictions on the common eligible excerpts.

The input is the private projection pinned by the published image-domain study;
only aggregate scale and tie counts are emitted. No expert ratings are read.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

PROJECTION_SHA256 = "e9f85fcd0d097b48f51a3cb54ee96c4fe80c1846304215aa3d6faee9cef04f51"


def summary(values, low, high):
    if any(type(v) not in (int, float) or not low <= v <= high for v in values):
        raise ValueError("missing or out-of-range prediction")
    span = high - low
    return {
        "n": len(values), "scale": [low, high],
        "minimum": min(values), "maximum": max(values),
        "exact_floor": sum(v == low for v in values),
        "exact_ceiling": sum(v == high for v in values),
        "within_lower_10_percent": sum(v <= low + span * .1 for v in values),
        "within_upper_10_percent": sum(v >= high - span * .1 for v in values),
        "all_case_pairs": len(values) * (len(values) - 1) // 2,
        "all_case_pair_ties": sum(a == b for a, b in itertools.combinations(values, 2)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projection", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    raw = args.projection.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PROJECTION_SHA256:
        raise ValueError("private projection does not match published study")
    projection = json.loads(raw)
    cases = projection["cases"]
    selected = [case for case in cases if case["eligible"]]
    if len(cases) != 12 or len(selected) != 10:
        raise ValueError("unexpected study geometry")
    result = {
        "source_projection_sha256": PROJECTION_SHA256,
        "selection": "Same ten of twelve excerpts passing the post-hoc image-domain coverage threshold of 0.88",
        "scope": "Retrospective flattened excerpts; one expert; image domain is not the same construct as direct emotion or readability.",
        "tie_denominator": "All 45 pairs of the ten selected excerpts, regardless of expert reference ties.",
        "image_domain": summary([c["image_observed"] for c in selected], 0, 18),
        "direct_emotion": summary([c["direct"]["emotion"] for c in selected], 1, 5),
        "direct_readability": summary([c["direct"]["readability"] for c in selected], 1, 5),
    }
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
