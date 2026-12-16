"""Summarize receipt-frozen original-versus-revision choices by critique arm."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN_SHA = "764bd83dab5970f582e1a5b52e392244aed6588402cb2508c24862290c5522f2"


def load(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Changed input: " + path.name)
    return json.loads(raw)


parser = argparse.ArgumentParser()
parser.add_argument("--freeze-sha256", required=True)
parser.add_argument("--output", required=True, type=Path)
args = parser.parse_args()
plan = load(HERE / "prepared/plan.json", PLAN_SHA)
freeze = load(HERE / "judgment-freeze.private.json", args.freeze_sha256)
if freeze.get("policy") != "revision_original_judgments_freeze_v1" or freeze.get("run_status") != "completed" or freeze.get("native_receipts_replayed") != 6 or freeze.get("plan_sha256") != PLAN_SHA:
    raise ValueError("Judgments are not fully frozen and replayed")
mapping = load(HERE / "private-map.json", plan["private_map_sha256"])
choices = {(r["pair"], r["order"]): r["choice"] for r in freeze["rows"]}
if set(choices) != {(i, order) for i in (1, 2, 3) for order in ("ab", "ba")}:
    raise ValueError("Judgment membership differs")
counts = {"cwr_informed": Counter(), "generic": Counter()}
for row in mapping["identical"]:
    counts[row["arm"]]["identical_to_original"] += 1
for row in mapping["changed_pairs"]:
    a, b = choices[(row["pair"], "ab")], choices[(row["pair"], "ba")]
    if "CANNOT_ASSESS" in (a, b):
        outcome = "cannot_assess_at_least_once"
    elif (a, b) == ("B", "A"):
        outcome = "revision_preferred_both_orders"
    elif (a, b) == ("A", "B"):
        outcome = "original_preferred_both_orders"
    elif (a, b) == ("TIE", "TIE"):
        outcome = "model_tie_both_orders"
    else:
        outcome = "mixed_orders"
    counts[row["arm"]][outcome] += 1
if any(sum(c.values()) != 4 for c in counts.values()):
    raise ValueError("Arm denominator differs")
result = {"policy": "posthoc_original_revision_comparison_v1", "source_cases": 4,
          "judged_changed_revisions": 3, "model_comparisons": 6,
          "arms": {arm: dict(sorted(value.items())) for arm, value in counts.items()},
          "limitations": ["outcome-informed synthetic cases", "same-model editor and judge", "original reference discloses original status", "not human preference or independent confirmation"],
          "judgment_freeze_sha256": args.freeze_sha256, "plan_sha256": PLAN_SHA}
with args.output.open("x", encoding="utf-8", newline="\n") as output:
    json.dump(result, output, ensure_ascii=False, sort_keys=True, indent=2)
    output.write("\n")
