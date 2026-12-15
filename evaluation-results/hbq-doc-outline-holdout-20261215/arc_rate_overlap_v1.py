"""Summarize two existing arc verdicts; do not read reader references."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

path = Path(sys.argv[1])
raw = path.read_bytes()
expected = "cc77e0faca331ccb488186da8742696e6af703d3e943796ed0dcdb16fc54081b"
if hashlib.sha256(raw).hexdigest() != expected:
    raise ValueError("Unexpected frozen predictions")
source = json.loads(raw)
counts = Counter()
for case in source["cases"]:
    for plot in case["plots"]:
        score = plot["score"]
        questions = {q["question_id"]: q["verdict"] for d in score["domains"] for q in d["questions"]}
        counts[(questions["craft.narrative.character_arc.rate"], questions["craft.narrative.character_arc.turns"])] += 1
if sum(counts.values()) != 46:
    raise ValueError("Unexpected number of completed outlines")
out = {
    "policy": "outline_arc_rate_overlap_v1",
    "source_sha256": expected,
    "completed_outlines": 46,
    "rate_unassessed_turns_yes": counts[("CANNOT_ASSESS", "YES")],
    "rate_unassessed_turns_no": counts[("CANNOT_ASSESS", "NO")],
    "rate_unassessed_turns_unassessed": counts[("CANNOT_ASSESS", "CANNOT_ASSESS")],
    "other_rate_verdicts": sum(n for (rate, _), n in counts.items() if rate != "CANNOT_ASSESS"),
    "limitation": "Saved model judgments only; a turn's causal preparation differs from the pacing of change. These counts do not justify substituting one criterion for the other or establish human agreement.",
}
sys.stdout.buffer.write((json.dumps(out, indent=2, sort_keys=True) + "\n").encode("utf-8"))
