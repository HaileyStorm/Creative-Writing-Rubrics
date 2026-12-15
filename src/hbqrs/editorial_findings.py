"""Make a private, readable view of a run's existing question judgments.

This does not evaluate the writing, change a score, or generate advice.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Mapping

from .core import HBQError, compiled_questions
from .strict_input import JSONL_LF_POLICY, load_structured_input, load_verdict_input


def _canonical_hash(value: Any) -> str:
    data = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def make_findings(compiled: Mapping[str, Any], manifest: Mapping[str, Any], verdicts: Any) -> dict[str, Any]:
    """Join existing verdicts to their exact run-bound questions; retain missingness."""
    config = manifest.get("configuration")
    if not isinstance(config, Mapping) or _canonical_hash(config) != manifest.get("config_sha256"):
        raise ValueError("Run configuration hash does not match")
    if _canonical_hash(compiled) != config.get("compiled_bundle_sha256"):
        raise ValueError("Compiled bundle does not match this run")
    if compiled.get("bundle_id") != config.get("bundle_id") or compiled.get("bundle_version") != config.get("bundle_version"):
        raise ValueError("Bundle identity differs from this run")
    selected = config.get("question_ids")
    if not isinstance(selected, list) or any(not isinstance(x, str) or not x for x in selected) or len(set(selected)) != len(selected):
        raise ValueError("Run question selection is invalid")
    rows = compiled_questions(compiled)
    questions = {row["question"]["id"]: row for row in rows}
    if len(questions) != len(rows) or not set(selected).issubset(questions):
        raise ValueError("Compiled question identities are ambiguous or incomplete")
    if not isinstance(verdicts, list):
        raise ValueError("Expected a verdict array or JSONL file")
    index: dict[str, Mapping[str, Any]] = {}
    for item in verdicts:
        if not isinstance(item, Mapping):
            raise ValueError("Invalid verdict")
        qid = item.get("question_id")
        if not isinstance(qid, str) or qid not in selected or qid in index:
            raise ValueError("Duplicate or unexpected verdict identity")
        if item.get("artifact_id") != config.get("artifact_id") or item.get("bundle_id") != config.get("bundle_id"):
            raise ValueError("Verdict artifact or bundle differs from this run")
        if item.get("verdict") not in ("YES", "NO", "NOT_APPLICABLE", "CANNOT_ASSESS"):
            raise ValueError("Unsupported verdict")
        if not isinstance(item.get("evidence"), list) or not isinstance(item.get("note", ""), str):
            raise ValueError("Invalid evidence or note")
        index[qid] = item
    findings: list[dict[str, Any]] = []
    counts = {key: 0 for key in ("YES", "NO", "NOT_APPLICABLE", "CANNOT_ASSESS", "MISSING")}
    for qid in selected:
        row = questions[qid]
        question = row["question"]
        if not isinstance(question.get("text"), str):
            raise ValueError("Question text is missing")
        verdict = index.get(qid)
        state = verdict["verdict"] if verdict is not None else "MISSING"
        counts[state] += 1
        findings.append({
            "question_id": qid,
            "role": row.get("role"),
            "domain": row.get("domain_title"),
            "question": question["text"],
            "verdict": state,
            "note": verdict.get("note", "") if verdict is not None else "",
            "evidence": verdict["evidence"] if verdict is not None else [],
        })
    return {
        "artifact_id": config.get("artifact_id"),
        "bundle_id": config.get("bundle_id"),
        "counts": counts,
        "findings": findings,
        "interpretation": "These are the judge's recorded observations, not verified facts or instructions to change the work. Missing and unassessed questions are not failures. Evidence and notes may contain private text.",
    }


def _display(value: str) -> str:
    # Prevent terminal escape and C0/C1 controls from being executed in a text view.
    return "".join(f"\\u{ord(ch):04x}" if (ord(ch) < 32 and ch not in "\n\t") or 127 <= ord(ch) <= 159 else ch for ch in value)


def format_findings(result: Mapping[str, Any], *, include_yes: bool = False) -> str:
    """Show review items first, keeping model observations and uncertainty explicit."""
    counts = result["counts"]
    lines = [
        f"Review notes for {_display(str(result['artifact_id']))} ({_display(str(result['bundle_id']))})",
        "These are the judge's recorded observations, not verified facts or instructions.",
        "Private source text may appear below. Missing and unassessed items are not failures.",
        "",
        "Recorded: " + ", ".join(f"{key} {counts[key]}" for key in counts),
    ]
    sections = [("NO — review these judgments", "NO"),
                ("CANNOT_ASSESS — needs context or review", "CANNOT_ASSESS"),
                ("MISSING — no recorded judgment", "MISSING")]
    if include_yes:
        sections.append(("YES — recorded strengths or observations", "YES"))
    for title, state in sections:
        rows = [row for row in result["findings"] if row["verdict"] == state]
        if not rows:
            continue
        lines.extend(("", title))
        for row in rows:
            lines.extend((f"- {_display(row['question'])} [{_display(str(row['role']))}; {_display(row['question_id'])}]",))
            if row["note"]:
                lines.append("  Judge note: " + _display(row["note"]).replace("\n", "\n    "))
            for evidence in row["evidence"]:
                if not isinstance(evidence, Mapping):
                    raise ValueError("Invalid evidence entry")
                reference = evidence.get("reference", "")
                detail = next((evidence[k] for k in ("exact_quote", "summary", "quote") if k in evidence), "")
                if not isinstance(reference, str) or not isinstance(detail, str):
                    raise ValueError("Invalid evidence text")
                lines.append("  Evidence" + (f" ({_display(reference)})" if reference else "") + (f": {_display(detail)}" if detail else ""))
    if counts["YES"] and not include_yes:
        lines.extend(("", "YES observations are omitted here; add --include-yes or use --json to inspect them."))
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiled", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--verdicts", type=Path, required=True)
    parser.add_argument("--include-yes", action="store_true", help="include YES observations in the text view")
    parser.add_argument("--json", action="store_true", help="output all selected observations as JSON")
    args = parser.parse_args()
    try:
        compiled, _ = load_structured_input(args.compiled)
        manifest, _ = load_structured_input(args.run)
        verdicts, _ = load_verdict_input(args.verdicts, policy=JSONL_LF_POLICY)
        if not isinstance(compiled, Mapping) or not isinstance(manifest, Mapping):
            raise ValueError("Compiled bundle and run manifest must be objects")
        result = make_findings(compiled, manifest, verdicts)
        output = (json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False) + "\n"
                  if args.json else format_findings(result, include_yes=args.include_yes))
        sys.stdout.buffer.write(output.encode("utf-8"))
    except (HBQError, OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
