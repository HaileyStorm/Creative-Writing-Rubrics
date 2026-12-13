"""Project the pinned private local replay receipt into aggregate-only JSON."""
import hashlib
import json
import sys
from pathlib import Path

EXPECTED = "2012829f7fc92537b99cc1cc63b7483112b0545da9943b91aa5a770161820866"

def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python reproduce.py PRIVATE_RECEIPT NEW_OUTPUT")
    raw = Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("private receipt hash mismatch")
    receipt = json.loads(raw)
    if receipt["original_observation"]["exit_code"] != 0:
        raise ValueError("original local replay did not complete")
    source = json.loads(receipt["original_observation"]["terminal_stdout_line"])
    result = {"policy": "mfa_saved_sol_scorer_sensitivity_v1", "scope": "selected development subset",
              "counts": source["counts"], "pairs": source["pairs"],
              "registered_pairs": source["registered_pairs"],
              "historically_loaded_unpinned_dependencies_attested": source["historically_loaded_unpinned_dependencies_attested"],
              "human_values_opened": source["human_values_opened"],
              "provider_calls_during_replay": source["provider_calls"],
              "private_receipt_sha256": EXPECTED}
    with Path(sys.argv[2]).open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, ensure_ascii=False, sort_keys=True, indent=2)
        handle.write("\n")

if __name__ == "__main__":
    main()
