"""Summarize saved imagery leaf states, without exporting case-level records."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIN = "939f59370272f692ab37552877f92d1576d2d6e86cd432c7b62c2bb93d690d69"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    raw = args.predictions.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Prediction source differs")
    data = json.loads(raw)
    rows = data["rows"]
    if data["original_state"] != "completed" or len(rows) != 27 or data["replayed_native_receipts"] != 81:
        raise ValueError("Unexpected source cohort")
    leaves = set(rows[0]["cwr"]["states"])
    if len(leaves) != 6 or any(set(row["cwr"]["states"]) != leaves for row in rows):
        raise ValueError("Inconsistent leaf membership")
    counts = {leaf: Counter(row["cwr"]["states"][leaf] for row in rows) for leaf in sorted(leaves)}
    vectors = Counter(tuple(row["cwr"]["states"][leaf] for leaf in sorted(leaves)) for row in rows)
    result = {"policy": "poetry_imagery_leaf_saturation_v1", "source_prediction_sha256": PIN,
              "analyzer_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "cases": len(rows), "type_counts": dict(Counter(row["type"] for row in rows)),
              "leaf_dispositions": {key: dict(value) for key, value in counts.items()},
              "distinct_leaf_state_vectors": len(vectors),
              "distinct_cwr_scores": len({str(row["cwr"]["score"]) for row in rows}),
              "exact_score_ceiling": sum(row["cwr"]["score"] == 100 for row in rows),
              "limits": ["Saved six-leaf subscore, not the complete poetry rubric.",
                         "Small, selected same-source development cohort; no new human values or provider calls.",
                         "State patterns describe this judge and prompt, not the cause or general prevalence of saturation."]}
    payload = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    with args.output.open("xb") as f:
        f.write(payload)
    print("aggregate_sha256", sha256(payload).hexdigest())
    print(json.dumps(result["leaf_dispositions"], sort_keys=True))

if __name__ == "__main__":
    main()
