"""Summarize exact quotation presence in the public repeatability study."""
import collections
import hashlib
import json
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
study = root / "evaluation-results/the-part-that-arrives-first-repeatability"
source_bytes = (study / "source.md").read_bytes()
source = source_bytes.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
digest = lambda b: hashlib.sha256(b).hexdigest()
summary = json.loads((study / "results/summary.json").read_bytes())
output = {"source_sha256": digest(source_bytes), "arms": {}, "limitations": [
    "One public story, one reported model and five runs per batching arm; rows reuse the same text and criteria.",
    "A literal source substring is not proof of relevance, entailment, correctness, or human alignment.",
    "A nonmatching quotation can be a paraphrase, ellipsis, encoding difference or reference to other context; it is not automatically fabricated.",
    "Counts cover verdict records, including supplemental and penalty criteria, not weighted score contributions.",
    "This is a post-hoc description of saved public outputs, not native attestation or a causal batch-size estimate.",
]}
for arm in ("hbq_batched_24", "hbq_single_batch"):
    base = study / "results" / arm
    provenance = json.loads((base / "provenance.json").read_bytes())
    if provenance["source_sha256"] != digest(source_bytes) or summary["source_sha256"] != digest(source_bytes):
        raise ValueError("Source identity differs")
    states = collections.defaultdict(collections.Counter)
    exact = total = 0
    inputs = {}
    for run in provenance["runs"]:
        name = run["run_id"] + "-verdicts.jsonl"
        raw = (base / name).read_bytes()
        if digest(raw) != run["verdicts_sha256"]:
            raise ValueError("Verdict bytes differ")
        inputs[name] = digest(raw)
        rows = [json.loads(line) for line in raw.decode("utf-8").splitlines()]
        if len(rows) != 178 or len({row["question_id"] for row in rows}) != 178:
            raise ValueError("Unexpected criterion inventory")
        for row in rows:
            values = [item.get("quote", "") for item in row.get("evidence", [])]
            if any(not isinstance(q, str) or not q for q in values):
                raise ValueError("Empty or non-string quotation requires separate interpretation")
            matched = [q in source for q in values]
            total += len(values)
            exact += sum(matched)
            bucket = "no_quotation" if not values else "one_or_more_exact" if any(matched) else "no_exact_quotation"
            states[row["verdict"]][bucket] += 1
    expected = summary["arms"][arm]["evidence_quote_exact_match"]
    if exact != expected["exact"] or total != expected["total"]:
        raise ValueError("Published quotation counts differ")
    output["arms"][arm] = {"verdict_records_by_state": {k: dict(sorted(v.items())) for k, v in sorted(states.items())},
                           "exact_quotations": exact, "all_quotations": total, "verdict_input_sha256": inputs}
sys.stdout.buffer.write((json.dumps(output, indent=2, sort_keys=True) + "\n").encode("utf-8"))
