"""Hypothetical exact-quotation-only sensitivity; never changes saved judgments."""
import copy
import hashlib
import json
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "src"))
from hbqrs.core import score_bundle

hashes = {}
def read(path):
    raw = path.read_bytes()
    hashes[path.relative_to(root).as_posix()] = hashlib.sha256(raw).hexdigest()
    return raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")

read(root / "src/hbqrs/core.py")
modules = json.loads(read(root / "registry/all_modules.json"))
bundles = json.loads(read(root / "bundles/all_bundles.json"))
bundle = next(b for b in bundles if b["bundle_id"] == "prose.short_story")
study = root / "evaluation-results/the-part-that-arrives-first-repeatability"
source = read(study / "source.md")
results = []
for arm in ("hbq_batched_24", "hbq_single_batch"):
    for n in range(1, 6):
        base = study / "results" / arm / f"run-{n:02d}"
        rows = [json.loads(line) for line in read(Path(str(base) + "-verdicts.jsonl")).splitlines()]
        saved = json.loads(read(Path(str(base) + "-score.json")))
        baseline = score_bundle(modules, bundle, rows, artifact_id="the-part-that-arrives-first")
        for key in ("final_score", "coverage", "status", "hard_gate_status"):
            if baseline[key] != saved[key]:
                raise ValueError(f"Baseline mismatch: {arm} {n} {key}")
        altered = copy.deepcopy(rows)
        changed = 0
        for row in altered:
            quotes = [e.get("quote", "") for e in row.get("evidence", [])]
            if row["verdict"] in ("YES", "NO") and not any(q and q in source for q in quotes):
                row["verdict"] = "CANNOT_ASSESS"
                changed += 1
        outcome = score_bundle(modules, bundle, altered, artifact_id="the-part-that-arrives-first")
        results.append({"arm": arm, "run": n, "changed_records": changed,
                        "baseline": {k: baseline[k] for k in ("final_score", "coverage", "status", "hard_gate_status")},
                        "hypothetical": {k: outcome[k] for k in ("final_score", "coverage", "status", "hard_gate_status")}})
out = {"interpretation": "Hypothetical strict exact-quote rule, not current policy or a judgment of evidence correctness.",
       "inputs_sha256": dict(sorted(hashes.items())), "runs": results}
raw = (json.dumps(out, indent=2, sort_keys=True) + "\n").encode("utf-8")
sys.stdout.buffer.write(raw)
