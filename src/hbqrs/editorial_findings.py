"""Make a private, readable view of a run's existing question judgments.

This does not evaluate the writing, change a score, or generate advice.
"""
from __future__ import annotations

import argparse
from bisect import bisect_left
import codecs
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, Mapping, Sequence

from .core import HBQError, compiled_questions
from .strict_input import JSONL_LF_POLICY, load_structured_input, load_verdict_input


def _canonical_hash(value: Any) -> str:
    data = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def _bound_sources(
    config: Mapping[str, Any], supplied: Mapping[str, bytes],
) -> dict[str, tuple[bytes, str, int]]:
    contexts = config.get("contexts")
    if not isinstance(contexts, list):
        raise ValueError("Run context input records are missing")
    expected = {"artifact": config.get("artifact")}
    expected.update({f"context:{i}": record for i, record in enumerate(contexts, 1)})
    if supplied.keys() != expected.keys():
        raise ValueError("Supply this run's artifact and all contexts in recorded order")
    sources = {}
    for source_id, record in expected.items():
        raw = supplied[source_id]
        if (not isinstance(raw, bytes) or not isinstance(record, Mapping)
                or type(record.get("bytes")) is not int or len(raw) != record["bytes"]
                or hashlib.sha256(raw).hexdigest() != record.get("sha256")):
            raise ValueError(f"Source bytes do not match the run: {source_id}")
        raw.decode("utf-8-sig")
        bom = len(codecs.BOM_UTF8) if raw.startswith(codecs.BOM_UTF8) else 0
        sources[source_id] = (raw, record["sha256"], bom)
    return sources


def _index_claims(claims: Sequence[Mapping[str, Any]]) -> dict[tuple[str, int], Mapping[str, Any]]:
    fields = {"question_id", "evidence_index", "source_id", "source_sha256", "start_byte", "end_byte"}
    indexed = {}
    for claim in claims:
        if (not isinstance(claim, Mapping) or set(claim) != fields
                or any(not isinstance(claim[key], str) or not claim[key] for key in
                       ("question_id", "source_id", "source_sha256"))
                or any(type(claim[key]) is not int for key in ("evidence_index", "start_byte", "end_byte"))
                or claim["evidence_index"] < 0):
            raise ValueError("Invalid evidence location claim")
        key = (claim["question_id"], claim["evidence_index"])
        if key in indexed:
            raise ValueError("Duplicate evidence location claim")
        indexed[key] = claim
    return indexed


def _span(
    status: str, source_id: str, source: tuple[bytes, str, int], start: int, end: int,
) -> dict[str, Any]:
    raw, digest, bom = source
    char_start = len(raw[bom:start].decode("utf-8"))
    return {
        "status": status, "source_id": source_id, "source_sha256": digest,
        "start_byte": start, "end_byte": end, "start_character": char_start,
        "end_character": char_start + len(raw[start:end].decode("utf-8")),
    }


def _crlf_location(encoded: bytes, sources: Mapping[str, tuple[bytes, str, int]]) -> dict[str, Any]:
    """Map a unique CRLF projection back to the original byte interval."""
    match = None
    for source_id, source in sources.items():
        raw, _, bom = source
        if b"\r\n" not in raw:
            continue
        for replacement, name in ((b"\n", "LF"), (b" ", "SPACE")):
            if replacement not in encoded:
                continue
            projected = raw.replace(b"\r\n", replacement)
            at = projected.find(encoded, bom)
            if at < 0:
                continue
            if match is not None or projected.find(encoded, at + 1) >= 0:
                return {"status": "ambiguous_crlf"}
            # Each collapsed pair before a boundary removes one byte.
            breaks = [m.start() - i for i, m in enumerate(re.finditer(b"\r\n", raw))]
            start = at + bisect_left(breaks, at)
            end = at + len(encoded) + bisect_left(breaks, at + len(encoded))
            if raw[start:end].replace(b"\r\n", replacement) != encoded:
                raise ValueError("CRLF source span did not reproduce the quote")
            match = _span("located_crlf_unclaimed", source_id, source, start, end)
            match["crlf_as"] = name
    return match or {"status": "not_found"}


def _locate(
    evidence: Mapping[str, Any], sources: Mapping[str, tuple[bytes, str, int]],
    claim: Mapping[str, Any] | None, *, locate_crlf: bool = False,
) -> dict[str, Any]:
    quote = evidence.get("exact_quote")
    if not isinstance(quote, str) or not quote.strip() or {"summary", "quote"}.intersection(evidence):
        if claim is not None:
            raise ValueError("Evidence location claims require typed exact quotes")
        return {"status": "not_checkable"}
    encoded = quote.encode("utf-8")
    if claim is not None:
        source_id = claim["source_id"]
        if source_id not in sources:
            return {"status": "claim_mismatch", "reason": "unknown_source"}
        source = sources[source_id]
        raw, digest, bom = source
        if claim["source_sha256"] != digest:
            return {"status": "claim_mismatch", "reason": "source_digest_differs"}
        start, end = claim["start_byte"], claim["end_byte"]
        if not bom <= start < end <= len(raw) or end - start != len(encoded) or raw[start:end] != encoded:
            return {"status": "claim_mismatch", "reason": "quote_span_differs"}
        return _span("verified_claim", source_id, source, start, end)

    match = None
    for source_id, source in sources.items():
        raw, _, bom = source
        start = raw.find(encoded, bom)
        if start < 0:
            continue
        if match is not None or raw.find(encoded, start + 1) >= 0:
            return {"status": "ambiguous"}
        match = (source_id, source, start, start + len(encoded))
    if match is not None:
        return _span("located_unique_unclaimed", *match)
    return _crlf_location(encoded, sources) if locate_crlf else {"status": "not_found"}


def make_findings(
    compiled: Mapping[str, Any], manifest: Mapping[str, Any], verdicts: Any, *,
    source_bytes: Mapping[str, bytes] | None = None,
    evidence_claims: Sequence[Mapping[str, Any]] = (),
    locate_crlf: bool = False,
    shared_passages: bool = False,
) -> dict[str, Any]:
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
    if evidence_claims and source_bytes is None:
        raise ValueError("Evidence location claims require explicit run source bytes")
    if locate_crlf and source_bytes is None:
        raise ValueError("CRLF location requires explicit run source bytes")
    sources = _bound_sources(config, source_bytes) if source_bytes is not None else None
    run_id = manifest.get("run_id")
    if sources is not None and (not isinstance(run_id, str) or not run_id.strip()):
        raise ValueError("Evidence locations require a nonempty manifest run ID")
    claims = _index_claims(evidence_claims)
    index: dict[str, Mapping[str, Any]] = {}
    for item in verdicts:
        if not isinstance(item, Mapping):
            raise ValueError("Invalid verdict")
        qid = item.get("question_id")
        if not isinstance(qid, str) or qid not in selected or qid in index:
            raise ValueError("Duplicate or unexpected verdict identity")
        if item.get("artifact_id") != config.get("artifact_id") or item.get("bundle_id") != config.get("bundle_id"):
            raise ValueError("Verdict artifact or bundle differs from this run")
        if sources is not None and item.get("run_id") != run_id:
            raise ValueError("Verdict run ID differs from the manifest")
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
        evidence = verdict["evidence"] if verdict is not None else []
        if sources is not None:
            located = []
            for i, item in enumerate(evidence):
                if not isinstance(item, Mapping):
                    raise ValueError("Invalid evidence entry")
                claim = claims.pop((qid, i), None)
                located.append({**item, "evidence_location": _locate(item, sources, claim, locate_crlf=locate_crlf)})
            evidence = located
        findings.append({
            "question_id": qid,
            "role": row.get("role"),
            "domain": row.get("domain_title"),
            "question": question["text"],
            "verdict": state,
            "note": verdict.get("note", "") if verdict is not None else "",
            "evidence": evidence,
        })
    if claims:
        raise ValueError("Evidence location claim does not identify a recorded evidence item")
    result = {
        "artifact_id": config.get("artifact_id"),
        "bundle_id": config.get("bundle_id"),
        "counts": counts,
        "findings": findings,
        "interpretation": "These are the judge's recorded observations, not verified facts or instructions to change the work. Missing and unassessed questions are not failures. Evidence and notes may contain private text.",
    }
    if sources is not None:
        result["evidence_location_policy"] = "exact_source_spans_v1"
        result["evidence_location_interpretation"] = (
            "Locations check exact source bytes only. Matching run IDs does not authenticate supplied verdicts. "
            "The judge's free-text reference and the quote's support for the verdict remain unverified. "
            "Explicit locations are caller claims."
        )
        if locate_crlf:
            result["evidence_location_policy"] = "exact_then_crlf_spans_v1"
            result["evidence_location_interpretation"] += (
                " Unclaimed quotes without a literal match may show a CRLF projection, not an exact match."
            )
    if shared_passages:
        if sources is None:
            raise ValueError("Shared passages require artifact bytes")
        result["no_passage_groups"] = _link_passages(findings)
    return result


def _display(value: str) -> str:
    # Prevent terminal escape and C0/C1 controls from being executed in a text view.
    return "".join(f"\\u{ord(ch):04x}" if (ord(ch) < 32 and ch not in "\n\t") or 127 <= ord(ch) <= 159 else ch for ch in value)


def _display_located(value: str) -> str:
    # Keep caller/model text distinct from tool-generated status lines.
    parts = ['"']
    for ch in value:
        if ch in '\\"':
            parts.append("\\" + ch)
        elif unicodedata.category(ch) in ("Cc", "Cf", "Cs", "Zl", "Zp"):
            parts.append(f"\\u{ord(ch):04x}" if ord(ch) <= 0xFFFF else f"\\U{ord(ch):08x}")
        else:
            parts.append(ch)
    parts.append('"')
    return "".join(parts)


def _reading_condition(config: Mapping[str, Any]) -> str:
    """Ignore only the directories of content-bound input records."""
    def bound(record: Any) -> dict[str, Any]:
        if (not isinstance(record, Mapping) or not isinstance(record.get("name"), str)
                or not record["name"] or type(record.get("bytes")) is not int or record["bytes"] < 0
                or not isinstance(record.get("sha256"), str) or len(record["sha256"]) != 64
                or any(c not in "0123456789abcdef" for c in record["sha256"])):
            raise ValueError("Repeat comparison requires named inputs with recorded byte counts and hashes")
        return {k: v for k, v in record.items() if k != "path"}

    if not isinstance(config.get("contexts"), list):
        raise ValueError("Repeat comparison requires recorded contexts")
    normalized = dict(config, artifact=bound(config.get("artifact")),
                      contexts=[bound(c) for c in config["contexts"]])
    if config.get("task_contract") is not None:
        normalized["task_contract"] = bound(config["task_contract"])
    return _canonical_hash(normalized)


_HIGHLIGHTS = {"verified_claim", "located_unique_unclaimed", "located_crlf_unclaimed"}
_PASSAGE_LABELS = {
    "same_set": "All located passages match.",
    "same_span": "At least one passage matches, but the sets differ.",
    "overlap": "At least half overlap for one pair, with different boundaries.",
    "small_overlap": "Passages overlap by less than half.",
    "disjoint": "Located passages are separate.",
    "unavailable": "One or both readings lack a located passage.",
}


def _artifact_spans(row):
    locations = (item["evidence_location"] for item in row["evidence"])
    return {(loc["start_byte"], loc["end_byte"]) for loc in locations
            if loc["status"] in _HIGHLIGHTS and loc["source_id"] == "artifact"}


def _link_passages(findings):
    """Link questions within one reading, without copying evidence or notes."""
    positives = [(r["question_id"], _artifact_spans(r)) for r in findings if r["verdict"] == "YES"]
    criticisms = {}
    for row in findings:
        if row["verdict"] != "NO":
            continue
        spans = _artifact_spans(row)
        for span in spans:
            criticisms.setdefault(span, []).append(row["question_id"])
        for question, other in positives:
            shared = {(max(a,c), min(b,d)) for a,b in spans for c,d in other
                      if 2*(min(b,d)-max(a,c)) >= max(b,d)-min(a,c)}
            if shared:
                row.setdefault("shared_passages", []).append({
                    "reading": 1, "yes_question_id": question,
                    "intersections_bytes": [list(pair) for pair in sorted(shared)],
                })
    return [{"reading": 1, "span_bytes": list(span), "question_ids": questions}
            for span, questions in sorted(criticisms.items()) if len(questions) > 1]


def _passage_relation(first, other):
    if not first or not other:
        return "unavailable"
    if first == other:
        return "same_set"
    if first & other:
        return "same_span"
    best = "disjoint"
    for a, b in first:
        for c, d in other:
            shared = min(b, d) - max(a, c)
            if shared > 0:
                if 2 * shared >= max(b, d) - min(a, c):
                    return "overlap"
                best = "small_overlap"
    return best


def _compare_no_passages(row: Mapping[str, Any], *, conflicts: bool = False) -> list[dict[str, Any]]:
    """Compare later NOs or opposing YESs to the first NO, using artifact bytes only."""
    readings = list(row.get("repeat_no_evidence", []))
    if row["verdict"] == "NO":
        readings.insert(0, {"reading": 1, "evidence": row["evidence"]})
    if conflicts:
        yes = list(row.get("conflict_yes_evidence", []))
        if row["verdict"] == "YES":
            yes.insert(0, {"reading": 1, "evidence": row["evidence"]})
        readings = readings[:1] + yes
    if len(readings) < 2:
        return []

    first = _artifact_spans(readings[0])
    other_key = "yes" if conflicts else "later_no"
    return [{"first_no": readings[0]["reading"], other_key: reading["reading"],
             "relation": _passage_relation(first, _artifact_spans(reading))} for reading in readings[1:]]


def compare_readings(compiled: Mapping[str, Any], readings: Sequence[tuple[Mapping[str, Any], Any]],
                     *, repeat_evidence: bool = False, conflict_evidence: bool = False,
                     strength_passages: bool = False, **options: Any) -> dict[str, Any]:
    """Compare matched readings, optionally including additional private evidence."""
    if len(readings) < 2:
        raise ValueError("Repeat comparison requires at least two readings")
    if strength_passages and options.get("source_bytes") is None:
        raise ValueError("Strength comparison requires run-bound sources")
    runs = {}
    for manifest, verdicts in readings:
        if not isinstance(manifest, Mapping):
            raise ValueError("Run manifest must be an object")
        run_id = manifest.get("run_id")
        if not isinstance(run_id, str) or not run_id.strip() or run_id in runs:
            raise ValueError("Repeat comparison requires distinct, nonempty run IDs")
        # Caller byte-span claims identify only the primary reading.
        inputs = options if not runs else {}
        if runs and (repeat_evidence or conflict_evidence or strength_passages or options.get("shared_passages")):
            inputs = {k:v for k,v in options.items() if k != "evidence_claims"}
        reading = make_findings(compiled, manifest, verdicts, **inputs)
        config = manifest["configuration"]
        judge = config.get("judge_id")
        if (not isinstance(judge, str) or not judge.strip()
                or any(v.get("run_id") != run_id or v.get("judge_id") != judge for v in verdicts)):
            raise ValueError("Verdict run or judge ID differs from its manifest")
        condition = _reading_condition(config)
        if not runs:
            primary, expected = reading, condition
        elif condition != expected:
            raise ValueError("Repeat configuration differs from the primary reading")
        runs[run_id] = manifest["config_sha256"]
        if len(runs) > 1 and reading.get("no_passage_groups"):
            primary["no_passage_groups"].extend(
                dict(group, reading=len(runs)) for group in reading["no_passage_groups"])
        for row, other in zip(primary["findings"], reading["findings"], strict=True):
            row.setdefault("reading_states", []).append(other["verdict"])
            if strength_passages and len(runs) > 1 and row["verdict"] == other["verdict"] == "YES":
                spans = _artifact_spans(other)
                row.setdefault("yes_passage_comparisons", []).append({
                    "later_yes": len(runs), "relation": _passage_relation(_artifact_spans(row), spans),
                    "later_spans_bytes": [list(pair) for pair in sorted(spans)],
                })
            if len(runs) > 1 and other.get("shared_passages"):
                row.setdefault("shared_passages", []).extend(
                    dict(link, reading=len(runs)) for link in other["shared_passages"])
            if len(runs) > 1 and other["verdict"] == "NO" and other["note"]:
                row.setdefault("repeat_no_notes", []).append({"reading": len(runs), "note": other["note"]})
            if (repeat_evidence or conflict_evidence) and len(runs) > 1 and other["verdict"] == "NO":
                row.setdefault("repeat_no_evidence", []).append({
                    "reading": len(runs), "evidence": other["evidence"],
                })
            if conflict_evidence and len(runs) > 1 and other["verdict"] == "YES":
                row.setdefault("conflict_yes_evidence", []).append({
                    "reading": len(runs), "evidence": other["evidence"], "note": other["note"],
                })
    for row in primary["findings"]:
        if strength_passages and _repeat_section(row["reading_states"]) != "YES":
            row.pop("yes_passage_comparisons", None)
        conflict = conflict_evidence and _repeat_section(row["reading_states"]) == "CONFLICT"
        if not conflict:
            row.pop("conflict_yes_evidence", None)
            if not repeat_evidence:
                row.pop("repeat_no_evidence", None)
        if "evidence_location_policy" in primary and (repeat_evidence or conflict):
            if comparisons := _compare_no_passages(row):
                row["no_passage_comparisons"] = comparisons
            if conflict:
                row["conflict_passage_comparisons"] = _compare_no_passages(row, conflicts=True)
    primary["repeat_comparison"] = {
        "policy": "matched_raw_states_v1",
        "runs": [{"run_id": k, "config_sha256": v} for k, v in runs.items()],
        "interpretation": (
            "States follow input order, primary first. Counts and unnumbered evidence refer to the primary reading. "
            "Recurrence does not establish correctness or independent execution."
        ),
    }
    return primary


def _append_evidence(lines, entries, state, located, display, prefix=""):
    has_usable_highlight = False
    for evidence in entries:
        if not isinstance(evidence, Mapping):
            raise ValueError("Invalid evidence entry")
        reference = evidence.get("reference", "")
        detail = next((evidence[k] for k in ("exact_quote", "summary", "quote") if k in evidence), "")
        if not isinstance(reference, str) or not isinstance(detail, str):
            raise ValueError("Invalid evidence text")
        lines.append(f"  {prefix}Evidence" + (f" ({display(reference)})" if reference else "") + (f": {display(detail)}" if detail else ""))
        if located:
            location = evidence["evidence_location"]
            status = location["status"]
            label = {
                "verified_claim": "Caller claim verified",
                "located_unique_unclaimed": "Unique exact occurrence; judge reference unverified",
                "claim_mismatch": "Caller claim does not match",
                "ambiguous": "Multiple exact occurrences; location unresolved",
                "ambiguous_crlf": "Multiple CRLF matches; location unresolved",
                "located_crlf_unclaimed": "CRLF projection; not a literal quote",
                "not_found": "Exact quote not found",
                "not_checkable": "No typed exact quote to locate",
            }[status]
            if status == "located_crlf_unclaimed":
                label += " (CRLF as " + location["crlf_as"] + ")"
            if status in _HIGHLIGHTS:
                has_usable_highlight = True
                label += f" ({location['source_id']}, bytes [{location['start_byte']}, {location['end_byte']}))"
            lines.append(f"  {prefix}Location: " + label)
    if located and state in ("NO", "CANNOT_ASSESS") and not has_usable_highlight:
        lines.append(f"  {prefix}No usable highlight. Review the relevant source text.")


def _repeat_section(states: list[str]) -> str:
    if "NO" in states:
        if "YES" in states:
            return "CONFLICT"
        return "NO" if all(s == "NO" for s in states) else "PARTIAL_NO"
    if "MISSING" in states or "CANNOT_ASSESS" in states:
        return "GAP"
    return "APPLICABILITY" if len(set(states)) > 1 else states[0]


def format_findings(result: Mapping[str, Any], *, include_yes: bool = False) -> str:
    """Show review items first, keeping model observations and uncertainty explicit."""
    counts = result["counts"]
    located = result.get("evidence_location_policy") in ("exact_source_spans_v1", "exact_then_crlf_spans_v1")
    comparison = result.get("repeat_comparison")
    display = _display_located if located or comparison else _display
    lines = [
        f"Review notes for {display(str(result['artifact_id']))} ({display(str(result['bundle_id']))})",
        "These are the judge's recorded observations, not verified facts or instructions.",
        "Private source text may appear below. Missing and unassessed items are not failures.",
        "",
        ("Primary reading: " if comparison else "Recorded: ") + ", ".join(f"{key} {counts[key]}" for key in counts),
    ]
    if located:
        lines.insert(3, result["evidence_location_interpretation"])
        lines.insert(4, (
            "A missing highlight tells you neither that there is a problem nor that the text is sound. "
            "Review the broader context even when a highlight is available."
        ))
    sections = [("NO — review these judgments", "NO"),
                ("CANNOT_ASSESS — needs context or review", "CANNOT_ASSESS"),
                ("MISSING — no recorded judgment", "MISSING")]
    if comparison:
        flags = [row["reading_states"].count("NO") for row in result["findings"]]
        lines.extend(("", comparison["interpretation"],
                      f"Questions marked NO: {sum(n > 0 for n in flags)} at least once, "
                      f"{flags.count(len(comparison['runs']))} in every reading."))
        sections = [("NO in every reading — review these judgments", "NO"),
                    ("Conflicting judgments — both YES and NO", "CONFLICT"),
                    ("NO with missing, unassessed or inapplicable readings", "PARTIAL_NO"),
                    ("Missing or unassessed in at least one reading — no negative judgment", "GAP"),
                    ("Applicability changed — YES and NOT_APPLICABLE", "APPLICABILITY")]
    if result.get("no_passage_groups"):
        lines.extend(("", "Passages cited for multiple NO judgments",
                      "Review these questions together. A shared passage may raise different issues."))
        for group in result["no_passage_groups"]:
            start, end = group["span_bytes"]
            questions = ", ".join(display(k) for k in group["question_ids"])
            lines.append(f"  Reading {group['reading']}, artifact bytes [{start}, {end}): {questions}")
    if include_yes:
        sections.append(("YES — recorded strengths or observations", "YES"))
    omitted_yes = counts["YES"]
    grouped = {}
    for row in result["findings"]:
        section = _repeat_section(row["reading_states"]) if comparison else row["verdict"]
        grouped.setdefault(section, []).append(row)
    for title, state in sections:
        rows = grouped.get(state, [])
        if not rows:
            continue
        lines.extend(("", title))
        for row in rows:
            lines.extend((f"- {display(row['question'])} [{display(str(row['role']))}; {display(row['question_id'])}]",))
            if comparison:
                states = row["reading_states"]
                label = f"NO in {states.count('NO')}/{len(states)} readings" if "NO" in states else "Readings"
                lines.append(f"  {label}: " + " / ".join(states))
                for pair in row.get("yes_passage_comparisons", []):
                    spans = ", ".join(f"[{a}, {b})" for a,b in pair["later_spans_bytes"])
                    lines.append(f"  Artifact quotes for YES readings 1 and {pair['later_yes']}: "
                                 + _PASSAGE_LABELS[pair["relation"]]
                                 + (f" Later artifact bytes: {spans}." if spans else ""))
                for pair in row.get("no_passage_comparisons", []):
                    lines.append(f"  Artifact quotes for NO readings {pair['first_no']} and {pair['later_no']}: "
                                 + _PASSAGE_LABELS[pair["relation"]])
                for pair in row.get("conflict_passage_comparisons", []):
                    lines.append(f"  Artifact quotes for NO reading {pair['first_no']} and YES reading {pair['yes']}: "
                                 + _PASSAGE_LABELS[pair["relation"]])
                if row["verdict"] == "YES":
                    omitted_yes -= 1
            for link in row.get("shared_passages", []):
                spans = ", ".join(f"[{a}, {b})" for a,b in link["intersections_bytes"])
                lines.append(f"  Reading {link['reading']}: also cited for YES on "
                             f"{display(link['yes_question_id'])} (artifact bytes {spans}).")
            if row["note"]:
                label = "Primary note" if comparison else "Judge note"
                lines.append(f"  {label}: " + display(row["note"]).replace("\n", "\n    "))
            if comparison and row["verdict"] in ("YES", "NO") and not row["evidence"]:
                lines.append("  Primary reading: No evidence recorded.")
            _append_evidence(lines, row["evidence"], row["verdict"], located, display, "Primary " if comparison else "")
            if comparison:
                for repeat in row.get("repeat_no_notes", []):
                    lines.append(f"  Reading {repeat['reading']} (NO): " + display(repeat["note"]))
                later = [(r["reading"], "NO", r) for r in row.get("repeat_no_evidence", [])]
                later.extend((r["reading"], "YES", r) for r in row.get("conflict_yes_evidence", []))
                for number, verdict, repeat in sorted(later):
                    prefix = f"Reading {number} ({verdict}) "
                    if repeat.get("note"):
                        lines.append(f"  Reading {number} ({verdict}): " + display(repeat["note"]))
                    if not repeat["evidence"]:
                        lines.append(f"  {prefix}No evidence recorded.")
                    else:
                        _append_evidence(lines, repeat["evidence"], verdict, located, display, prefix)
    if omitted_yes and not include_yes:
        prefix = "Other YES" if comparison else "YES"
        lines.extend(("", prefix + " observations are omitted here; add --include-yes or use --json to inspect them."))
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiled", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--verdicts", type=Path, required=True)
    parser.add_argument("--repeat", type=Path, nargs=2, action="append", metavar=("RUN", "VERDICTS"),
                        help="compare raw states from another matching reading; repeat for additional runs")
    parser.add_argument("--repeat-evidence", action="store_true",
                        help="include private evidence from later NO judgments; requires --repeat")
    parser.add_argument("--conflict-evidence", action="store_true",
                        help="include later YES and NO evidence on conflicting questions; requires --repeat")
    parser.add_argument("--shared-passages", action="store_true",
                        help="group NOs citing the same passage and link overlapping YES citations; requires --artifact")
    parser.add_argument("--include-yes", action="store_true", help="include YES observations in the text view")
    parser.add_argument("--strength-passages", action="store_true",
                        help="compare artifact locations for unanimous YESs; implies --include-yes")
    parser.add_argument("--json", action="store_true", help="output all selected observations as JSON")
    parser.add_argument("--artifact", type=Path, help="locate evidence against this run-bound artifact")
    parser.add_argument("--locate-crlf", action="store_true",
                        help="also locate unclaimed quotes with CRLF rendered as LF or one space")
    parser.add_argument("--context", type=Path, action="append", default=[], help="run-bound context in recorded order; repeat as needed")
    parser.add_argument("--evidence-claims", type=Path, help="verify explicit caller source and byte-span claims from JSON")
    args = parser.parse_args()
    if args.strength_passages and (not args.repeat or args.artifact is None):
        parser.error("--strength-passages requires --repeat and --artifact")
    if args.shared_passages and args.artifact is None:
        parser.error("--shared-passages requires --artifact")
    if args.repeat_evidence and not args.repeat:
        parser.error("--repeat-evidence requires --repeat")
    if args.conflict_evidence and not args.repeat:
        parser.error("--conflict-evidence requires --repeat")
    try:
        compiled, _ = load_structured_input(args.compiled)
        manifest, _ = load_structured_input(args.run)
        verdicts, _ = load_verdict_input(args.verdicts, policy=JSONL_LF_POLICY)
        if not isinstance(compiled, Mapping) or not isinstance(manifest, Mapping):
            raise ValueError("Compiled bundle and run manifest must be objects")
        if args.artifact is None and (args.context or args.evidence_claims is not None or args.locate_crlf):
            raise ValueError("--context, --evidence-claims and --locate-crlf require --artifact")
        source_bytes = None
        if args.artifact is not None:
            source_bytes = {"artifact": args.artifact.read_bytes()}
            source_bytes.update({f"context:{i}": path.read_bytes() for i, path in enumerate(args.context, 1)})
        claims = []
        if args.evidence_claims is not None:
            record, _ = load_structured_input(args.evidence_claims)
            if (not isinstance(record, Mapping) or set(record) != {"policy", "claims"}
                    or record["policy"] != "exact_source_spans_v1" or not isinstance(record["claims"], list)):
                raise ValueError("Invalid evidence-claims document")
            claims = record["claims"]
        if args.repeat:
            readings = [(manifest, verdicts)]
            for run_path, verdict_path in args.repeat:
                other, _ = load_structured_input(run_path)
                records, _ = load_verdict_input(verdict_path, policy=JSONL_LF_POLICY)
                readings.append((other, records))
            result = compare_readings(compiled, readings, repeat_evidence=args.repeat_evidence,
                                      conflict_evidence=args.conflict_evidence,
                                      strength_passages=args.strength_passages,
                                      shared_passages=args.shared_passages,
                                      source_bytes=source_bytes, evidence_claims=claims, locate_crlf=args.locate_crlf)
        else:
            result = make_findings(compiled, manifest, verdicts, source_bytes=source_bytes,
                                   evidence_claims=claims, locate_crlf=args.locate_crlf,
                                   shared_passages=args.shared_passages)
        output = (json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False) + "\n"
                  if args.json else format_findings(result, include_yes=args.include_yes or args.strength_passages))
        sys.stdout.buffer.write(output.encode("utf-8"))
    except (HBQError, OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
