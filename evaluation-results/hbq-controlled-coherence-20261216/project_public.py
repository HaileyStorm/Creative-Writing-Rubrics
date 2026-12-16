"""Create an aggregate-only report from the retained private analysis."""
from collections import Counter
from hashlib import sha256
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("private_aggregate", type=Path)
args = parser.parse_args()
raw = args.private_aggregate.read_bytes()
if sha256(raw).hexdigest() != "4f480065a74dd5d2d5082db75f21a36816140593befe80a189f9df4a5df613ba":
    raise ValueError("Private aggregate changed")
data = json.loads(raw)
if data["run_status"] != "completed" or data["planned_pairs"] != 3 or data["completed_cases"] != 6:
    raise ValueError("Incomplete diagnostic")
transitions = Counter()
for pair in data["pairs"]:
    if pair["state"] != "complete":
        raise ValueError("Incomplete pair")
    for item in pair["criterion_transitions"]:
        key = (item["question_id"], item["consistent"], item["inconsistent"])
        transitions[key] += 1
output = {
    "policy": "controlled_coherence_public_summary_v1",
    "planned_pairs": 3,
    "completed_pairs": 3,
    "completed_cases": data["completed_cases"],
    "comparisons": data["comparisons"],
    "criterion_transitions": [
        {"question_id": q, "consistent": a, "inconsistent": b, "pairs": n}
        for (q, a, b), n in sorted(transitions.items())
    ],
    "private_aggregate_sha256": sha256(raw).hexdigest(),
    "prediction_sha256": data["prediction_sha256"],
    "plan_sha256": data["plan_sha256"],
    "limitations": data["limitations"],
}
print(json.dumps(output, sort_keys=True, indent=2, allow_nan=False))
