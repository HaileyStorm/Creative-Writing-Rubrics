"""Project a saved private imagery analysis to aggregate-only publication."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys


SOURCE_SHA = "d9f2c5c88407972c6e6fcc8503f62a2557e8be0338e3fe2925d9a75a3861b1ff"
METHODS = ("cwr", "direct", "sensory", "words")
PANELS = ("all_behavioral", "main_eeg")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", type=Path, help="Private saved aggregate")
    args = parser.parse_args()
    raw = args.analysis.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError("Private source aggregate changed")
    source = json.loads(raw)
    result = {
        "policy": "poetry_sensory_reader_public_v1",
        "source_aggregate_sha256": SOURCE_SHA,
        "plan_sha256": source["plan_sha256"],
        "replayed_native_receipts": source["replayed_native_receipts"],
        "run_state": source["run_state"],
        "model_arm_dispositions": source["model_arm_dispositions"],
        "reader_values_opened_only_for_model_complete_cases": source["reader_values_opened_only_for_model_complete_cases"],
        "distinct_readers_with_usable_ratings": source["distinct_readers_with_usable_ratings"],
        "main_eeg_tsv_verified_in_projection": source["main_eeg_tsv_verified_in_projection"],
        "primary_panel": source["primary_panel"],
        "limits": source["limits"],
        "panels": {},
    }
    for panel in PANELS:
        original = source["panels"][panel]
        entry = {k: original[k] for k in (
            "planned_poems", "common_available_poems", "reader_means_available",
            "planned_pairs", "pairs_unavailable_on_common_support",
            "reader_observation_dispositions", "valid_reader_poem_observations",
            "valid_per_poem_min", "valid_per_poem_max", "common_pairs",
            "same_type_and_block", "conditional_poem_bootstrap",
        )}
        if "development_screen" in original:
            entry["development_screen"] = original["development_screen"]
        entry["common_support_distributions"] = {
            method: {key: value for key, value in original["common_support_distributions"][method].items()
                     if key != "distribution_exact_scores"}
            for method in METHODS
        }
        result["panels"][panel] = entry
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


if __name__ == "__main__":
    main()
