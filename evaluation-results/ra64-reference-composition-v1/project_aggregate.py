"""Project the exact saved RA64 aggregate; writes JSON to stdout."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys


PRIVATE_RESULT_SHA256 = "51dabc305f9e585644385f7945289abeeac67c3d0a2e1a2e06dad7b648ad9c26"
AXES = ("creativity", "originality", "surprise", "value")
METHODS = ("cwr", "cwr_saved_candidate", "claude", "gemini", "gpt4o")
CONTRASTS = ("cwr_minus_claude", "cwr_minus_gemini", "cwr_minus_gpt4o",
             "cwr_saved_candidate_minus_cwr")


def public_number(value):
    return round(float(Fraction(value["exact"])), 4)


def project(raw):
    if hashlib.sha256(raw).hexdigest() != PRIVATE_RESULT_SHA256:
        raise ValueError("Saved input does not match the exact aggregate SHA-256")
    source = json.loads(raw)
    output = {
        "policy": "ra64_saved_reference_composition_public_v1",
        "private_result_sha256": PRIVATE_RESULT_SHA256,
        "primary_axis": "creativity",
        "frozen_story_records": source["selected_stories"],
        "saved_selected_rating_rows": source["references_used"],
        "cue_by_split_strata": source["strata"],
        "rounded_decimal_places": 4,
        "axes": {},
    }
    for axis in AXES:
        row = source["axes"][axis]
        result = {k: row[k] for k in ("planned_pairs", "strict_mean_pairs", "mean_ties", "nonempty_strata")}
        if axis == "creativity":
            sensitivity = row["strict_pair_direction_sensitivity"]
            result["direction_sensitivity"] = {
                k: sensitivity[k] for k in ("stable_direction", "can_reverse", "can_tie", "can_reverse_and_tie")
            }
        for weighting in ("pooled", "equal_nonempty_stratum"):
            stats = row[weighting]
            ranges = stats["one_rating_per_story_delta_extrema"]
            projection = {"one_rating_per_story_delta_extrema": {
                k: [public_number(v) for v in ranges[k]] for k in CONTRASTS}}
            if axis == "creativity":
                mean = stats["reference_regimes"]["two_rating_mean"]["pair_credit"]
                projection["two_rating_mean_pair_credit"] = {k: public_number(mean[k]) for k in METHODS}
            result[weighting] = projection
        output["axes"][axis] = result
    return (json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="retained private result.json")
    args = parser.parse_args()
    sys.stdout.buffer.write(project(args.source.read_bytes()))


if __name__ == "__main__":
    main()
