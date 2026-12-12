"""Replay public batching judgments with one hypothetical applicability change."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys

QUESTION = "core.voice_and_stylistic_identity.project_fidelity"
ARMS = {"hbq_batched_24": ("NOT_APPLICABLE", "CANNOT_ASSESS"),
        "hbq_single_batch": ("CANNOT_ASSESS", "NOT_APPLICABLE")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repository", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root = args.repository.resolve()
    sys.path.insert(0, str(root / "src"))
    from hbqrs.core import score_bundle

    hashes = {}

    def read(path):
        raw = path.read_bytes()
        hashes[path.relative_to(root).as_posix()] = hashlib.sha256(raw).hexdigest()
        return raw.decode("utf-8")

    read(root / "src/hbqrs/core.py")
    modules = json.loads(read(root / "registry/all_modules.json"))
    bundles = json.loads(read(root / "bundles/all_bundles.json"))
    bundle = next(b for b in bundles if b["bundle_id"] == "prose.short_story")
    base = root / "evaluation-results/the-part-that-arrives-first-repeatability/results"
    results = []
    for arm, (original, hypothetical) in ARMS.items():
        for i in range(1, 6):
            rows = [json.loads(line) for line in read(base / arm / f"run-{i:02d}-verdicts.jsonl").splitlines()]
            saved = json.loads(read(base / arm / f"run-{i:02d}-score.json"))
            matches = [r for r in rows if r["question_id"] == QUESTION]
            if len(rows) != 178 or len(matches) != 1 or matches[0]["verdict"] != original:
                raise ValueError("saved bank or target state changed")
            baseline = score_bundle(modules, bundle, rows, artifact_id="the-part-that-arrives-first")
            for key in ("final_score", "coverage", "status", "hard_gate_status"):
                if baseline[key] != saved[key]:
                    raise ValueError(f"current scorer does not reproduce saved {key}: {arm} run {i}")
            altered = copy.deepcopy(rows)
            next(r for r in altered if r["question_id"] == QUESTION)["verdict"] = hypothetical
            alternative = score_bundle(modules, bundle, altered, artifact_id="the-part-that-arrives-first")
            results.append({"arm": arm, "run": i, "original_state": original,
                            "hypothetical_state": hypothetical,
                            "saved": {k: baseline[k] for k in ("final_score", "coverage", "status")},
                            "hypothetical": {k: alternative[k] for k in ("final_score", "coverage", "status")}})
    output = {"question_id": QUESTION, "inputs_sha256": dict(sorted(hashes.items())), "runs": results}
    args.output.write_bytes((json.dumps(output, indent=2, sort_keys=True) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
