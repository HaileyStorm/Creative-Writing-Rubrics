"""Deterministic, transport-neutral building blocks for long-form HBQ-RS runs.

The functions in this module do not contact a model provider.  Callers supply
small callbacks for route selection, map construction, atomic evaluation, and
optional synthesis.  Every callback result is validated locally before it can
advance the workflow.
"""

from __future__ import annotations

from copy import deepcopy
from html import escape
import hashlib
import json
import math
import re
from typing import Any, Callable, Mapping, Sequence

from jsonschema import Draft202012Validator

from .core import HBQError, index_bundles, index_modules, load_data, task_contract_schema_name, route_selection_schema_name
from .paths import schema_dir


RouteSelector = Callable[[Mapping[str, Any]], Mapping[str, Any]]
MapBuilder = Callable[[Mapping[str, Any]], Mapping[str, Any]]
Evaluator = Callable[[Mapping[str, Any]], Mapping[str, Any]]
Synthesizer = Callable[[Mapping[str, Any]], Mapping[str, Any]]

_CHAPTER_HEADING = re.compile(
    r"^(?:#{1,6}\s*)?(?:"
    r"(?:chapter|chap\.?|part|book)\s+(?:[0-9]+|[ivxlcdm]+|[a-z]+)(?:\s*[:.\-\u2014]\s*.+)?"
    r"|(?:prologue|epilogue|interlude|afterword)(?:\s*[:.\-\u2014]\s*.+)?"
    r")(?:\s*)$",
    re.IGNORECASE,
)
# Version 2 is retained for reconstruction of previously recorded workflows.
_CHAPTER_HEADING_V3 = re.compile(
    r"^(?:#{1,6}\s*)?(?:"
    r"(?:chapter|chap\.?|part|book)\s+(?:[0-9]+|[ivxlcdm]+|[a-z]|"
    r"one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|"
    r"thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|"
    r"first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|"
    r"eleventh|twelfth|thirteenth|fourteenth|fifteenth|sixteenth|"
    r"seventeenth|eighteenth|nineteenth|twentieth|thirtieth|fortieth|"
    r"fiftieth|sixtieth|seventieth|eightieth|ninetieth|hundredth)"
    r"(?:\s*[:.\-\u2014]\s*.+)?"
    r"|(?:prologue|epilogue|interlude|afterword)(?:\s*[:.\-\u2014]\s*.+)?"
    r")(?:\s*)$", re.IGNORECASE,
)
# V4 additionally recognizes a terminal period, such as "CHAPTER II.".
_CHAPTER_HEADING_V4 = re.compile(
    _CHAPTER_HEADING_V3.pattern.replace(r"(?:\s*)$", r"\.?(?:\s*)$"), re.IGNORECASE
)
_NUMBERED_HEADING_ID = re.compile(
    r"^(?:#{1,6}\s*)?(chapter|chap\.?|part|book)\s+([0-9]+|[a-z]+)", re.IGNORECASE
)


def _numbered_heading_identity(heading: str) -> tuple[str, str] | None:
    match = _NUMBERED_HEADING_ID.match(heading)
    if not match:
        return None
    kind, number = (part.casefold() for part in match.groups())
    return ("chapter" if kind.startswith("chap") else kind, number)


def _contents_heading_identity_v5(heading: str) -> tuple[str, str] | None:
    numbered = _numbered_heading_identity(heading)
    if numbered is not None:
        return numbered
    name = heading.casefold().rstrip(".").strip()
    if name in {"prologue", "epilogue", "interlude", "afterword"}:
        return ("standalone", name)
    return None


_SECTION_BREAK = re.compile(r"^\s*(?:\*{3,}|-{3,}|_{3,}|#{3,})\s*$")
_GENERIC_GATE_TERMS = (
    "requested operation",
    "follow the brief",
    "task fidelity",
    "overall quality",
    "author's goals",
    "authors goals",
)
_SUBJECTIVE_GATE_TERMS = (
    "compelling",
    "effective",
    "evocative",
    "interesting",
    "beautiful",
    "satisfying",
    "voice",
    "tone",
    "style",
    "mood",
    "genre feel",
)
_COMPLETION_STATUSES = {"complete", "work_in_progress", "excerpt", "unknown"}


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _schema(name: str) -> dict[str, Any]:
    value = load_data(schema_dir() / name)
    if not isinstance(value, dict):
        raise HBQError(f"Schema {name} is not a JSON object")
    return value


def _validate_schema(value: Mapping[str, Any], schema: Mapping[str, Any], label: str) -> None:
    errors = sorted(Draft202012Validator(schema).iter_errors(value), key=lambda error: list(error.absolute_path))
    if not errors:
        return
    first = errors[0]
    location = "/".join(str(item) for item in first.absolute_path) or "<root>"
    raise HBQError(f"{label} does not satisfy its strict schema at {location}: {first.message}")


def _line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _local_evaluation_metadata(kind: str, text: str) -> dict[str, Any]:
    visible_lines = [line.strip() for line in text.splitlines() if line.strip()]
    brief_nonprose_front_matter = (
        kind == "front_matter"
        and len(visible_lines) <= 4
        and sum(len(line) for line in visible_lines) <= 256
        and not re.search(r"[.!?]", text)
    )
    return {
        "eligible": not brief_nonprose_front_matter,
        "reason": "brief_nonprose_front_matter" if brief_nonprose_front_matter else "substantive_unit",
    }


def segment_longform(text: str, *, artifact_id: str = "artifact", segmentation_version: int = 6) -> dict[str, Any]:
    """Split source text into source-preserving deterministic units.

    Explicit chapter-like headings are preferred.  When none exist, section
    breaks delimit units; otherwise the complete source is one work unit.
    Character spans are zero-based half-open Python string offsets.  Joining
    every returned ``text`` field reproduces the input byte-for-byte after the
    caller's original decoding.
    """

    if not isinstance(text, str) or not text:
        raise HBQError("Long-form source text must be a non-empty string")
    if not isinstance(artifact_id, str) or not artifact_id:
        raise HBQError("artifact_id must be a non-empty string")

    if type(segmentation_version) is not int or not 2 <= segmentation_version <= 10:
        raise HBQError("Unsupported long-form segmentation version")
    heading_pattern = {2: _CHAPTER_HEADING, 3: _CHAPTER_HEADING_V3}.get(segmentation_version, _CHAPTER_HEADING_V4)

    lines = text.splitlines(keepends=True)
    starts: list[int] = []
    headings: dict[int, str] = {}
    heading_ends: dict[int, int] = {}
    offset = 0
    for line in lines:
        visible = line.rstrip("\r\n")
        if heading_pattern.fullmatch(visible.strip()):
            starts.append(offset)
            headings[offset] = visible.strip().lstrip("#").strip()
            heading_ends[offset] = offset + len(line)
        offset += len(line)

    if segmentation_version >= 4 and len(starts) >= 3:
        # A compact list of headings followed by the same numbered headings
        # later is likely a table of contents. Preserve its text as front matter.
        def has_contents_prefix(pos: int) -> bool:
            if segmentation_version < 5:
                return False
            prefix = text[max(0, pos - 2000):pos].splitlines()
            for index in range(len(prefix) - 1, -1, -1):
                label = prefix[index].strip().lstrip("#").strip().casefold().rstrip(":")
                if label in {"contents", "table of contents"}:
                    intervening = [line for line in prefix[index + 1:] if line.strip()]
                    return len(intervening) <= 4 and sum(len(line) for line in intervening) <= 600
            return False

        def wrapped_repeated_heading(previous: int, current: int) -> bool:
            """Accept one repeated, immediately following wrapped title line."""
            gap = text[heading_ends[previous]:current].splitlines()
            lines = [line.strip() for line in gap if line.strip()]
            identity = _numbered_heading_identity(headings[previous])
            if (not gap or not gap[0].strip() or len(lines) != 1 or len(lines[0]) > 160
                    or identity is None or headings[previous].endswith(('.', '!', '?'))):
                return False
            for pos in starts:
                if pos <= current or _numbered_heading_identity(headings[pos]) != identity:
                    continue
                next_end = min((end for end in (text.find("\n", heading_ends[pos]),
                                                  text.find("\r", heading_ends[pos])) if end != -1),
                               default=len(text))
                following = text[heading_ends[pos]:next_end].strip()
                if headings[pos] == headings[previous] and following == lines[0]:
                    return True
            return False

        def contents_entries(use_extended: bool) -> set[int]:
            runs: list[list[int]] = []
            run = [starts[0]]
            extended = use_extended and has_contents_prefix(run[0])
            identity_for = _contents_heading_identity_v5 if extended else _numbered_heading_identity
            identities = {identity_for(headings[starts[0]])}
            for previous, current in zip(starts, starts[1:]):
                line_end = heading_ends[previous]
                identity = identity_for(headings[current])
                adjacent = not text[line_end:current].strip()
                if extended and not adjacent:
                    adjacent = wrapped_repeated_heading(previous, current)
                if adjacent and (identity is None or identity not in identities):
                    run.append(current)
                    identities.add(identity)
                else:
                    runs.append(run)
                    run = [current]
                    extended = use_extended and has_contents_prefix(current)
                    identity_for = _contents_heading_identity_v5 if extended else _numbered_heading_identity
                    identities = {identity_for(headings[current])}
            runs.append(run)
            ignored: set[int] = set()
            for run in runs:
                if len(run) < 3:
                    continue
                extended = use_extended and has_contents_prefix(run[0])
                identity_for = _contents_heading_identity_v5 if extended else _numbered_heading_identity
                later = {identity_for(headings[pos]) for pos in starts if pos > run[-1]}
                if extended and sum(
                    _numbered_heading_identity(headings[pos]) in later
                    for pos in run if _numbered_heading_identity(headings[pos]) is not None
                ) < 3:
                    continue
                for pos in run:
                    identity = identity_for(headings[pos])
                    if identity is not None and identity in later:
                        ignored.add(pos)
            return ignored

        ignored = contents_entries(False)
        if segmentation_version >= 5:
            ignored |= contents_entries(True)
        if segmentation_version >= 6:
            # Some contents lines put an unpunctuated title after the number.
            # A hyphen in a number can make just those entries look like a
            # regular heading. Match a whole explicit list against later,
            # standalone body headings before suppressing those boundaries.
            list_line = re.compile(r'^\s*(chapter|part)\s+([a-z]+(?:-[a-z]+)?|[0-9]+)(?:\s+.*)?\s*$', re.I)
            body_line = re.compile(r'^\s*(chapter|part)\s+([a-z]+(?:-[a-z]+)?|[0-9]+)\.?\s*$', re.I)
            offsets = []
            cursor = 0
            for line in lines:
                offsets.append(cursor)
                cursor += len(line)
            for i, line in enumerate(lines):
                if line.strip().lstrip('#').strip().casefold().rstrip(':') not in {'contents', 'table of contents'}:
                    continue
                entries = []
                blank_lines = 0
                for j in range(i + 1, len(lines)):
                    if not lines[j].strip():
                        blank_lines += 1
                        if entries and blank_lines >= 2:
                            break
                        continue
                    blank_lines = 0
                    match = list_line.fullmatch(lines[j].rstrip('\r\n'))
                    if not match:
                        break
                    entries.append((offsets[j], tuple(x.casefold() for x in match.groups())))
                if len(entries) < 3:
                    continue
                after = entries[-1][0]
                later = set()
                for pos in starts:
                    if pos <= after:
                        continue
                    match = body_line.fullmatch(headings[pos])
                    if match:
                        later.add(tuple(x.casefold() for x in match.groups()))
                repeated = {identity for _, identity in entries if identity in later}
                if len(repeated) >= 3:
                    ignored.update(pos for pos, identity in entries if identity in repeated and pos in headings)
        starts = [pos for pos in starts if pos not in ignored]
        headings = {pos: heading for pos, heading in headings.items() if pos not in ignored}

    roman_chapters = False
    if segmentation_version >= 8 and not any(
        (_numbered_heading_identity(headings[pos]) or (None,))[0] == "chapter"
        for pos in starts
    ):
        # Explicit opt-in for editions that put a Roman numeral on its own
        # line, followed immediately by a short title and then a blank line.
        # Recognize the format only after the first three candidates are I,
        # II, III; later numerals remain as printed, including source errors.
        candidates = []
        line_offset = 0
        for index, line in enumerate(lines):
            number = line.strip()
            if (index + 2 < len(lines)
                    and (index == 0 or not lines[index - 1].strip())
                    and re.fullmatch(r"[IVXLCDM]{1,9}", number)
                    and 0 < len(lines[index + 1].strip()) <= 120
                    and not lines[index + 2].strip()):
                candidates.append((line_offset, number))
            line_offset += len(line)
        if [number for _, number in candidates[:3]] == ["I", "II", "III"]:
            roman_chapters = True
            for pos, number in candidates:
                starts.append(pos)
                headings[pos] = number
            starts.sort()

    if segmentation_version >= 7 and (roman_chapters or any(
        (_numbered_heading_identity(headings[pos]) or (None,))[0] == "chapter"
        for pos in starts
    )):
        # Explicit chapter-only scope: leave book/part labels in their source
        # text, but do not create independent units for those labels.
        starts = [pos for pos in starts if
                  (_numbered_heading_identity(headings[pos]) or (None,))[0] not in {"book", "part"}]
        headings = {pos: headings[pos] for pos in starts}

    if segmentation_version >= 9:
        # Opt-in: attach a parent heading and its brief formatted epigraph to
        # the first chapter of that part, rather than the preceding chapter.
        # This deliberately recognizes a narrow print convention, not document
        # hierarchy or all possible epigraphs. Ambiguous matches stay unchanged.
        parent_kinds = "part|book|phase|volume" if segmentation_version >= 10 else "part|book|phase"
        parent = re.compile(
            rf"(?:{parent_kinds})[ \t]+(?:[0-9]+|[ivxlcdm]+|"
            r"one|two|three|four|five|six|seven|eight|nine|ten|"
            r"first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)\.?",
            re.IGNORECASE,
        )
        candidates: dict[int, list[tuple[int, bool]]] = {}
        cursor = 0
        for index, line in enumerate(lines):
            visible = line.rstrip("\r\n")
            if (parent.fullmatch(visible) and (index == 0 or not lines[index - 1].strip())):
                chapter = next((start for start in starts if start > cursor), None)
                if chapter is not None and chapter - (cursor + len(line)) <= 1200:
                    identity = _numbered_heading_identity(headings[chapter])
                    first_chapter = (identity in {("chapter", "1"), ("chapter", "i"),
                                                   ("chapter", "one"), ("chapter", "first")}
                                     or (roman_chapters and headings[chapter] == "I"))
                    gap = text[cursor + len(line):chapter].splitlines()
                    between = [part.strip() for part in gap if part.strip()]
                    separated = bool(gap) and not gap[0].strip() and not gap[-1].strip()
                    quote = (bool(between) and
                             ((between[0].startswith('_"') and between[0].endswith('"_')) or
                              (between[0].startswith('_“') and between[0].endswith('”_'))) and
                             bool(between[0][2:-2].strip()))
                    epigraph = (separated and (not between or
                                (len(between) in {1, 2} and quote and
                                 (len(between) == 1 or
                                  (between[1].startswith("--") and bool(between[1][2:].strip()))))))
                    if first_chapter:
                        candidates.setdefault(chapter, []).append((cursor, epigraph))
            cursor += len(line)
        for chapter, parents in candidates.items():
            if len(parents) == 1 and parents[0][1]:
                pos = parents[0][0]
                starts[starts.index(chapter)] = pos
                headings[pos] = headings.pop(chapter)
        starts.sort()

    kinds: dict[int, str] = {}
    if starts:
        if starts[0] != 0:
            starts.insert(0, 0)
            kinds[0] = "front_matter"
        for start in headings:
            kinds[start] = "chapter"
    else:
        starts = [0]
        offset = 0
        for line in lines:
            end = offset + len(line)
            if _SECTION_BREAK.fullmatch(line.rstrip("\r\n")) and end < len(text):
                starts.append(end)
            offset = end
        starts = sorted(set(starts))
        for start in starts:
            kinds[start] = "section" if len(starts) > 1 else "work"

    units: list[dict[str, Any]] = []
    for ordinal, start in enumerate(starts, start=1):
        end = starts[ordinal] if ordinal < len(starts) else len(text)
        unit_text = text[start:end]
        digest = _sha256_text(unit_text)
        units.append(
            {
                "unit_id": f"unit-{ordinal:04d}-{digest[:12]}",
                "ordinal": ordinal,
                "kind": kinds[start],
                "heading": headings.get(start),
                "span": {"start": start, "end": end},
                "lines": {
                    "start": _line_number(text, start),
                    "end": _line_number(text, max(start, end - 1)),
                },
                "char_count": len(unit_text),
                "sha256": digest,
                "local_evaluation": _local_evaluation_metadata(kinds[start], unit_text),
                "text": unit_text,
            }
        )

    if not any(unit["local_evaluation"]["eligible"] for unit in units):
        for unit in units:
            unit["local_evaluation"] = {"eligible": True, "reason": "only_available_unit"}

    if "".join(unit["text"] for unit in units) != text:
        raise HBQError("Internal segmentation error: units do not reconstruct the source")
    return {
        "segmentation_version": segmentation_version,
        "artifact_id": artifact_id,
        "source_sha256": _sha256_text(text),
        "char_count": len(text),
        "unit_count": len(units),
        "units": units,
    }


def resolve_local_bundle_plan(
    *,
    bundles: Sequence[dict[str, Any]],
    global_bundle_id: str,
    artifact_kind: str,
    segmentation: Mapping[str, Any],
    explicit_local_bundle_id: str | None = None,
) -> dict[str, str]:
    """Resolve the local rubric without asking a model or reducing coverage.

    An explicit selection always wins.  Otherwise, chapter-only substantive
    units use the unique catalog bundle whose scope is exactly ``chapter``.
    Mixed or non-chapter segmentation, or the absence of such a bundle, safely
    falls back to the global rubric.  Multiple exact candidates are rejected
    because choosing among them would require an unstated policy.
    """

    bundle_index = index_bundles(bundles)
    if global_bundle_id not in bundle_index:
        raise HBQError(f"Unknown global bundle {global_bundle_id!r}")
    if explicit_local_bundle_id is not None:
        if explicit_local_bundle_id not in bundle_index:
            raise HBQError(f"Unknown local bundle {explicit_local_bundle_id!r}")
        return {
            "global_bundle_id": global_bundle_id,
            "local_bundle_id": explicit_local_bundle_id,
            "local_bundle_mode": (
                "explicit_global_deep"
                if explicit_local_bundle_id == global_bundle_id
                else "explicit"
            ),
        }

    eligible_units = [
        unit for unit in segmentation["units"] if unit["local_evaluation"]["eligible"]
    ]
    if not eligible_units or any(unit["kind"] != "chapter" for unit in eligible_units):
        return {
            "global_bundle_id": global_bundle_id,
            "local_bundle_id": global_bundle_id,
            "local_bundle_mode": "global_fallback_mixed_or_nonchapter",
        }

    candidates = sorted(
        bundle_id
        for bundle_id, bundle in bundle_index.items()
        if artifact_kind in bundle.get("artifact_types", [])
        and set(bundle.get("valid_scopes", [])) == {"chapter"}
    )
    if len(candidates) > 1:
        raise HBQError(
            "Automatic local-bundle selection is ambiguous for chapter scope: "
            + ", ".join(candidates)
        )
    if candidates:
        return {
            "global_bundle_id": global_bundle_id,
            "local_bundle_id": candidates[0],
            "local_bundle_mode": "scope_auto",
        }
    return {
        "global_bundle_id": global_bundle_id,
        "local_bundle_id": global_bundle_id,
        "local_bundle_mode": "global_fallback_no_scope_bundle",
    }


def catalog_snapshot(
    modules: Sequence[dict[str, Any]], bundles: Sequence[dict[str, Any]]
) -> dict[str, list[dict[str, Any]]]:
    """Return a compact, deterministic catalog suitable for route selection."""

    module_by_id = index_modules(modules)
    bundle_by_id = index_bundles(bundles)
    return {
        "bundles": [
            {
                "bundle_id": bundle_id,
                "title": str(record.get("title", bundle_id)),
                "description": str(record.get("description", "")),
                "artifact_types": list(record.get("artifact_types", [])),
                "valid_scopes": list(record.get("valid_scopes", [])),
                "module_ids": list(record.get("module_ids", [])),
            }
            for bundle_id, record in sorted(bundle_by_id.items())
        ],
        "modules": [
            {
                "module_id": module_id,
                "title": str(record.get("title", module_id)),
                "description": str(record.get("description", "")),
                "artifact_types": list(record.get("artifact_types", [])),
                "valid_scopes": list(record.get("valid_scopes", [])),
            }
            for module_id, record in sorted(module_by_id.items())
        ],
    }


def make_completion_contract(completion_status: str) -> dict[str, Any]:
    """Return the deterministic evaluation policy for supplied completion state."""

    if completion_status not in _COMPLETION_STATUSES:
        raise HBQError(f"Unknown completion_status: {completion_status!r}")
    incomplete = completion_status in {"work_in_progress", "excerpt"}
    completion_only_verdict = (
        "NOT_APPLICABLE" if incomplete else "EVALUATE" if completion_status == "complete" else "CANNOT_ASSESS"
    )
    return {
        "contract_version": 1,
        "completion_status": completion_status,
        "incomplete": incomplete,
        "completion_only_criterion_verdict": completion_only_verdict,
        "unavailable_supplied_evidence_verdict": "CANNOT_ASSESS",
        "assess_supplied_scope_craft": True,
        "assess_supplied_scope_continuity": True,
        "applicable_binding_requirements": "evaluate",
        "applicable_weighted_goals": "score",
    }


def make_route_request(
    segmentation: Mapping[str, Any],
    modules: Sequence[dict[str, Any]],
    bundles: Sequence[dict[str, Any]],
    *,
    artifact_kind: str,
    declared_scope: str,
    completion_status: str,
    driving_prompt: str = "",
    project_context: str = "",
    sample_text: str = "",
    local_sample_limit: int | None = None,
    required_bundle_id: str | None = None,
) -> dict[str, Any]:
    """Build the data passed to a route-selector callback.

    ``sample_text`` is caller-selected; the core never silently extracts or
    sends source text.  A remote adapter can therefore disclose the exact
    request before transport.
    """

    make_completion_contract(completion_status)
    if local_sample_limit is not None and local_sample_limit < 1:
        raise HBQError("Local sample limit must be positive")
    return {
        "request_version": 1,
        "artifact_profile": {
            "artifact_id": segmentation["artifact_id"],
            "artifact_kind": artifact_kind,
            "declared_scope": declared_scope,
            "completion_status": completion_status,
            "unit_count": segmentation["unit_count"],
            "source_sha256": segmentation["source_sha256"],
        },
        "unit_inventory": [
            {
                "unit_id": unit["unit_id"],
                "ordinal": unit["ordinal"],
                "kind": unit["kind"],
                "heading": unit["heading"],
                "char_count": unit["char_count"],
                "sha256": unit["sha256"],
                "local_evaluation": deepcopy(unit["local_evaluation"]),
            }
            for unit in segmentation["units"]
        ],
        "driving_prompt": driving_prompt,
        "project_context": project_context,
        "sample_text": sample_text,
        "local_sample_limit": local_sample_limit,
        "local_coverage_mode": "complete" if local_sample_limit is None else "sampled",
        "required_bundle_id": required_bundle_id,
        "catalog": catalog_snapshot(modules, bundles),
        "response_schema": _schema("hbq_route_selection.schema.json"),
        "task_contract_schema": _schema("hbq_task_contract.schema.json"),
    }


def _require_atomic(question: str, label: str) -> None:
    lowered = question.casefold()
    if question.count("?") != 1 or "\n" in question or ";" in question:
        raise HBQError(f"{label} must contain one atomic binary question")
    if "and/or" in lowered:
        raise HBQError(f"{label} uses an ambiguous conjunction; split it into atomic questions")


def validate_task_contract(
    contract: Mapping[str, Any],
    *,
    artifact_id: str,
    unit_ids: Sequence[str],
    work_scope_aliases: Sequence[str] = (),
    expected_completion_status: str | None = None,
) -> dict[str, Any]:
    """Validate a task contract and the non-schema gate-safety invariants."""

    value = deepcopy(dict(contract))
    _validate_schema(value, _schema(task_contract_schema_name(value)), "Task contract")
    if value["artifact_id"] != artifact_id:
        raise HBQError("Task contract artifact_id does not match the segmented artifact")
    if (
        expected_completion_status is not None
        and value["context"]["completion_status"] != expected_completion_status
    ):
        raise HBQError("Task contract completion_status does not match the declared artifact status")

    aliases = {alias for alias in work_scope_aliases if alias and alias != "work"}
    for collection in (value["weighted_goals"], value["binding_requirements"]):
        for item in collection:
            item["applies_to"] = list(
                dict.fromkeys("work" if scope in aliases else scope for scope in item["applies_to"])
            )

    allowed_scopes = {"work", *unit_ids}
    identifiers: set[str] = set()
    for collection, id_key in (
        (value["preferences"], "id"),
        (value["priorities"], "id"),
        (value["weighted_goals"], "goal_id"),
        (value["binding_requirements"], "requirement_id"),
    ):
        for item in collection:
            identifier = item[id_key]
            if identifier in identifiers:
                raise HBQError(f"Task contract identifier is not unique: {identifier}")
            identifiers.add(identifier)

    for goal in value["weighted_goals"]:
        _require_atomic(goal["atomic_question"], f"Weighted goal {goal['goal_id']}")
        unknown = set(goal["applies_to"]) - allowed_scopes
        if unknown:
            raise HBQError(f"Weighted goal {goal['goal_id']} references unknown scopes: {sorted(unknown)}")

    for requirement in value["binding_requirements"]:
        label = f"Binding requirement {requirement['requirement_id']}"
        question = requirement["atomic_question"]
        _require_atomic(question, label)
        lowered = question.casefold()
        if any(term in lowered for term in (*_GENERIC_GATE_TERMS, *_SUBJECTIVE_GATE_TERMS)):
            raise HBQError(
                f"{label} is generic or subjective; represent it as a weighted_goal instead of a gate"
            )
        unknown = set(requirement["applies_to"]) - allowed_scopes
        if unknown:
            raise HBQError(f"{label} references unknown scopes: {sorted(unknown)}")
    return value


def _validate_local_plan(
    plan: Mapping[str, Any], segmentation: Mapping[str, Any], local_sample_limit: int | None
) -> None:
    """Check a schema-valid local plan against the actual source inventory."""
    unit_ids = [unit["unit_id"] for unit in segmentation["units"]]
    eligible_unit_ids = [
        unit["unit_id"]
        for unit in segmentation["units"]
        if unit["local_evaluation"]["eligible"]
    ]
    local_unit_ids = plan["unit_ids"]
    coverage_mode = plan["coverage_mode"]
    if local_sample_limit is None:
        if local_unit_ids != eligible_unit_ids or coverage_mode != "complete":
            raise HBQError(
                "Without an explicit local sample limit, local evaluation must cover every substantive unit in order"
            )
    elif len(local_unit_ids) > local_sample_limit:
        raise HBQError(
            f"Sampling plan selected {len(local_unit_ids)} units, exceeding the declared limit of {local_sample_limit}"
        )
    expected_mode = "complete" if local_unit_ids == eligible_unit_ids else "sampled"
    if coverage_mode != expected_mode:
        raise HBQError(f"Local coverage mode must be {expected_mode!r} for the selected unit set")
    unknown_units = set(local_unit_ids) - set(unit_ids)
    if unknown_units:
        raise HBQError(f"Sampling plan references unknown units: {sorted(unknown_units)}")
    ineligible_units = set(local_unit_ids) - set(eligible_unit_ids)
    if ineligible_units:
        raise HBQError(
            f"Local evaluation plan includes non-substantive front matter: {sorted(ineligible_units)}"
        )
    unit_position = {unit_id: index for index, unit_id in enumerate(unit_ids)}
    if local_unit_ids != sorted(local_unit_ids, key=unit_position.__getitem__):
        raise HBQError("Local evaluation unit IDs must preserve deterministic source order")
    stratified: set[str] = set()
    for stratum in plan["strata"]:
        outside_sample = set(stratum["unit_ids"]) - set(local_unit_ids)
        if outside_sample:
            raise HBQError(f"Sampling stratum {stratum['name']!r} contains unselected units")
        stratified.update(stratum["unit_ids"])
    if stratified != set(local_unit_ids):
        raise HBQError("Every selected local unit must appear in at least one declared stratum")


def _route_contract(route: Mapping[str, Any], segmentation: Mapping[str, Any]) -> dict[str, Any]:
    profile = route["artifact_profile"]
    return validate_task_contract(
        route["task_contract"],
        artifact_id=segmentation["artifact_id"],
        unit_ids=[unit["unit_id"] for unit in segmentation["units"]],
        work_scope_aliases=[profile["declared_scope"]],
        expected_completion_status=profile["completion_status"],
    )


def validate_route_selection(
    selection: Mapping[str, Any],
    *,
    segmentation: Mapping[str, Any],
    modules: Sequence[dict[str, Any]],
    bundles: Sequence[dict[str, Any]],
    local_sample_limit: int | None = None,
    binding_contract_approved: bool = False,
    expected_completion_status: str | None = None,
) -> dict[str, Any]:
    """Validate a model-selected route against the exact local catalog."""

    value = deepcopy(dict(selection))
    nested_contract = value.get("task_contract")
    route_schema = _schema(route_selection_schema_name(nested_contract if isinstance(nested_contract, Mapping) else {}))
    _validate_schema(value, route_schema, "Route selection")

    module_by_id = index_modules(modules)
    bundle_by_id = index_bundles(bundles)
    bundle_id = value["selected_bundle_id"]
    if bundle_id not in bundle_by_id:
        raise HBQError(f"Route selected unknown bundle: {bundle_id}")
    bundle = bundle_by_id[bundle_id]
    selected_modules = value["selected_module_ids"]
    unknown_modules = set(selected_modules) - set(module_by_id)
    if unknown_modules:
        raise HBQError(f"Route selected unknown modules: {sorted(unknown_modules)}")
    outside_bundle = set(selected_modules) - set(bundle.get("module_ids", []))
    if outside_bundle:
        raise HBQError(f"Route selected modules not owned by {bundle_id}: {sorted(outside_bundle)}")

    profile = value["artifact_profile"]
    if expected_completion_status is not None and profile["completion_status"] != expected_completion_status:
        raise HBQError("Route completion_status does not match the declared artifact status")
    if profile["unit_count"] != segmentation["unit_count"]:
        raise HBQError("Route unit_count does not match deterministic segmentation")
    if profile["source_sha256"] != segmentation["source_sha256"]:
        raise HBQError("Route source_sha256 does not match deterministic segmentation")
    artifact_types = set(bundle.get("artifact_types", []))
    if artifact_types and profile["artifact_kind"] not in artifact_types:
        raise HBQError(f"Bundle {bundle_id} does not support artifact type {profile['artifact_kind']!r}")
    valid_scopes = set(bundle.get("valid_scopes", []))
    if valid_scopes and profile["declared_scope"] not in valid_scopes:
        raise HBQError(f"Bundle {bundle_id} does not support scope {profile['declared_scope']!r}")

    _validate_local_plan(value["sampling_plan"], segmentation, local_sample_limit)
    reason_ids = {reason["catalog_id"] for reason in value["selection_reasons"]}
    unknown_reason_ids = reason_ids - {bundle_id, *selected_modules}
    if unknown_reason_ids:
        raise HBQError(f"Route gives selection reasons for unselected catalog IDs: {sorted(unknown_reason_ids)}")
    if bundle_id not in reason_ids:
        raise HBQError(f"Route lacks a selection reason for bundle {bundle_id}")
    value["task_contract"] = _route_contract(value, segmentation)
    if value["task_contract"]["binding_requirements"] and not binding_contract_approved:
        raise HBQError(
            "Automatic route selection cannot create binding requirements; "
            "supply a validated, artifact-bound task contract override"
        )
    return value


def complete_local_evaluation_plan(
    selection: Mapping[str, Any], segmentation: Mapping[str, Any]
) -> dict[str, Any]:
    """Freeze complete ordered local coverage independently of model routing."""

    value = deepcopy(dict(selection))
    unit_ids = [
        unit["unit_id"]
        for unit in segmentation["units"]
        if unit["local_evaluation"]["eligible"]
    ]
    value["sampling_plan"] = {
        "coverage_mode": "complete",
        "unit_ids": unit_ids,
        "strata": [{"name": "complete local evaluation", "unit_ids": unit_ids}],
        "global_map_required": True,
        "rationale": (
            "Default complete coverage evaluates every substantive deterministic unit in source order; "
            "brief non-prose front matter remains included in the mandatory whole-work pass."
        ),
    }
    return value


def make_map_request(
    segmentation: Mapping[str, Any], route_selection: Mapping[str, Any]
) -> dict[str, Any]:
    """Build the exact request expected by a map-builder callback."""

    return {
        "request_version": 1,
        "artifact_id": segmentation["artifact_id"],
        "source_sha256": segmentation["source_sha256"],
        "completion_status": route_selection["artifact_profile"]["completion_status"],
        "units": deepcopy(segmentation["units"]),
        "task_contract": deepcopy(route_selection["task_contract"]),
        "response_schema": _schema("hbq_long_form_map.schema.json"),
    }


def validate_long_form_map(
    work_map: Mapping[str, Any], *, segmentation: Mapping[str, Any]
) -> dict[str, Any]:
    """Validate a long-form map against its source identity and unit inventory."""

    value = deepcopy(dict(work_map))
    _validate_schema(value, _schema("hbq_long_form_map.schema.json"), "Long-form map")
    if value["artifact_id"] != segmentation["artifact_id"]:
        raise HBQError("Long-form map artifact_id does not match the segmented artifact")
    if value["source_sha256"] != segmentation["source_sha256"]:
        raise HBQError("Long-form map source_sha256 does not match the segmented artifact")

    expected_units = [unit["unit_id"] for unit in segmentation["units"]]
    mapped_units = [unit["unit_id"] for unit in value["units"]]
    if mapped_units != expected_units:
        raise HBQError("Long-form map must contain every deterministic unit exactly once and in order")
    known = set(expected_units)
    for ledger in value["state_ledgers"]:
        for change in ledger["changes"]:
            if change["unit_id"] not in known:
                raise HBQError(f"State ledger references unknown unit {change['unit_id']}")
    for link in value["distant_links"]:
        if link["setup_unit_id"] not in known or link["payoff_unit_id"] not in known:
            raise HBQError("Distant setup/payoff link references an unknown unit")
    return value


def _reject_boolean_interval(value: Any, label: str = "Score interval") -> None:
    if isinstance(value, bool):
        raise HBQError(f"{label} must not be a boolean")
    if isinstance(value, Mapping):
        for key in ("observed", "lower", "upper"):
            if isinstance(value.get(key), bool):
                raise HBQError(f"{label}.{key} must be a number, not a boolean")


def _reject_boolean_normalized_result(value: Mapping[str, Any]) -> None:
    # Validate only the known consumed numeric fields. Missing/optional fields,
    # null intervals and all other historical normalized values stay untouched.
    if isinstance(value.get("coverage"), bool):
        raise HBQError("Score result coverage must be a number, not a boolean")
    _reject_boolean_interval(value.get("score"), "Score result interval")
    domains = value.get("domains", ())
    if isinstance(domains, Sequence) and not isinstance(domains, (str, bytes)):
        for index, domain in enumerate(domains):
            if isinstance(domain, Mapping):
                if isinstance(domain.get("coverage"), bool):
                    raise HBQError(f"Domain {index} coverage must be a number, not a boolean")
                _reject_boolean_interval(domain.get("score"), f"Domain {index} interval")


def _interval(value: Any) -> dict[str, float] | None:
    _reject_boolean_interval(value)
    if not isinstance(value, Mapping):
        return None
    keys = ("observed", "lower", "upper")
    if not all(isinstance(value.get(key), (int, float)) for key in keys):
        return None
    if not 0 <= value["lower"] <= value["upper"] <= 100:
        raise HBQError("Score interval must stay within 0..100 and lower must not exceed upper")
    if not value["lower"] <= value["observed"] <= value["upper"]:
        raise HBQError("Observed score must fall inside its interval")
    return {key: round(float(value[key]), 4) for key in keys}


def normalize_score_result(
    score_report: Mapping[str, Any], *, scope_id: str, label: str
) -> dict[str, Any]:
    """Reduce a deterministic score report to the reader-facing report shape."""

    if "control_state" in score_report and "score" in score_report:
        _reject_boolean_normalized_result(score_report)
        if "scope_id" in score_report and score_report["scope_id"] != scope_id:
            raise HBQError("Evaluator result scope does not match the requested scope")
        result = deepcopy(dict(score_report))
        result["scope_id"] = scope_id
        result["label"] = label
        return result

    from .scoring_v2 import score_report_version

    score_report_version(score_report)

    state = score_report.get("hard_gate_status", score_report.get("status"))
    if state not in {"VALID", "INVALID", "UNRESOLVED", "PROVISIONAL", "INELIGIBLE"}:
        raise HBQError(f"Score report has unsupported control state: {state!r}")
    coverage = score_report.get("coverage")
    if isinstance(coverage, bool) or not isinstance(coverage, (int, float)) or not 0 <= float(coverage) <= 1:
        raise HBQError("Score report coverage must be a number from 0 to 1")

    domains: list[dict[str, Any]] = []
    for domain in score_report.get("domains", []):
        if not isinstance(domain, Mapping):
            raise HBQError("Score report domains must be objects")
        domain_coverage = domain.get("coverage", 0)
        if domain_coverage is not None and (
            isinstance(domain_coverage, bool) or not isinstance(domain_coverage, (int, float)) or not 0 <= float(domain_coverage) <= 1
        ):
            raise HBQError("Domain coverage must be null or a number from 0 to 1")
        domain_score = _interval(domain.get("score"))
        if domain_coverage is None and domain_score is not None:
            raise HBQError("A domain without coverage cannot have a score")
        domains.append(
            {
                "domain_id": str(domain.get("domain_id", "domain")),
                "title": str(domain.get("title", domain.get("domain_id", "Domain"))),
                "coverage": None if domain_coverage is None else round(float(domain_coverage), 4),
                "score": domain_score,
            }
        )
    return {
        "scope_id": scope_id,
        "label": label,
        "control_state": state,
        "coverage": round(float(coverage), 4),
        "score": _interval(score_report.get("final_score")),
        "domains": domains,
        "weight_profile": deepcopy(score_report.get("weight_profile")),
        "confidence_diagnostics": deepcopy(score_report.get("confidence_diagnostics")),
    }


def _bounds_without_observation(score: Any) -> dict[str, float] | None:
    if not isinstance(score, Mapping) or "observed" not in score or score["observed"] is not None:
        return None
    lower, upper = score.get("lower"), score.get("upper")
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) for value in (lower, upper)):
        return None
    if not 0 <= lower <= upper <= 100:
        return None
    return {"lower": round(float(lower), 4), "upper": round(float(upper), 4)}


def _report_score_result(result: Mapping[str, Any], raw_score: Mapping[str, Any]) -> dict[str, Any]:
    """Add display information without changing normalization or synthesis inputs."""
    report_result = dict(result)
    if "control_state" in raw_score and "score" in raw_score:
        # Already-normalized callback output has no raw scorer fields to recover.
        return report_result
    status = raw_score.get("status")
    if isinstance(status, str) and status in {"SCORED", "PROVISIONAL", "UNRESOLVED", "INELIGIBLE"}:
        report_result["score_status"] = status
    bounds = _bounds_without_observation(raw_score.get("final_score"))
    if bounds is not None:
        report_result["unobserved_bounds"] = bounds
    report_domains = []
    for domain, raw_domain in zip(result["domains"], raw_score.get("domains", []), strict=True):
        bounds = _bounds_without_observation(raw_domain.get("score")) if domain["coverage"] is not None else None
        report_domains.append(dict(domain, unobserved_bounds=bounds) if bounds is not None else domain)
    report_result["domains"] = report_domains
    return report_result


def _report_with_score_details(
    report: Mapping[str, Any],
    global_result: Mapping[str, Any],
    local_results: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    by_id = {result["scope_id"]: result for result in local_results}
    enriched = dict(
        report,
        global_result=global_result,
        local_results=[by_id[result["scope_id"]] for result in report["local_results"]],
    )
    _validate_workflow_score_details(enriched)
    return enriched


_SCORE_STATUSES = {
    "VALID": {"SCORED", "PROVISIONAL"}, "INVALID": {"INELIGIBLE"},
    "UNRESOLVED": {"UNRESOLVED"}, "INELIGIBLE": {"INELIGIBLE"}, "PROVISIONAL": {"PROVISIONAL"},
}


def _validate_score_status(control: str | None, status: Any, score: Mapping[str, Any] | None) -> None:
    """Check recorded scorer claims without inferring eligibility from rounded coverage."""
    allowed = set.union(*_SCORE_STATUSES.values()) if control is None else _SCORE_STATUSES.get(control, set())
    if not isinstance(status, str) or status not in allowed:
        raise HBQError("Saved scorer status conflicts with its control gate")
    if status == "SCORED" and score is None:
        raise HBQError("SCORED requires an observed score")


def _validate_workflow_score_details(report: Mapping[str, Any]) -> None:
    _validate_schema(report, _schema("hbq_long_form_workflow_report.schema.json"), "Long-form workflow report")
    contract = report["completion_contract"]
    if contract != make_completion_contract(contract["completion_status"]):
        raise HBQError("Report completion policy contradicts the declared completion status")
    if report["global_result"] is not None and report["global_result"]["scope_id"] != "work":
        raise HBQError("Report global result does not identify the whole work")
    route = report["route"]
    selected = route["local_unit_ids"]
    # A different digest for the same source position is not another unit.
    positions = [int(unit_id.split("-")[1]) for unit_id in selected]
    excluded = [int(unit_id.split("-")[1]) for unit_id in route["non_substantive_unit_ids"]]
    represented = positions + excluded
    count = report["artifact"]["unit_count"]
    if (positions != sorted(positions) or len(set(represented)) != len(represented)
            or min(represented) < 1 or max(represented) > count):
        raise HBQError("Invalid local coverage: unit positions must be distinct, in range and selected in source order")
    if excluded and excluded != [1]:
        raise HBQError("Only the first unit can be excluded as non-substantive front matter")
    expected = "complete" if len(represented) == count else "sampled"
    if route["local_coverage_mode"] != expected:
        raise HBQError("Local coverage mode differs from the selected and excluded unit counts")
    # Standalone whole-work views may omit local diagnostics entirely.
    if report["local_results"] and [r["scope_id"] for r in report["local_results"]] != selected:
        raise HBQError("Local results must match every selected unit in source order")
    for result in (report["global_result"], *report["local_results"]):
        if result is None:
            continue
        if "score_status" in result:
            _validate_score_status(result["control_state"], result["score_status"], result["score"])
        for item in (result, *result["domains"]):
            _interval(item["score"])
            if "unobserved_bounds" not in item:
                continue
            bounds = item["unobserved_bounds"]
            if not 0 <= bounds["lower"] <= bounds["upper"] <= 100:
                raise HBQError("Unobserved score bounds must be finite and ordered within 0..100")
    hierarchy = report["hierarchical_score"]
    if hierarchy is not None:
        for part in (hierarchy, hierarchy["global_component"], hierarchy["local_component"]):
            _interval(part["score"])
        _validate_report_hierarchy(hierarchy, report["global_result"], report["local_results"])


def _validate_report_hierarchy(
    hierarchy: Mapping[str, Any], global_result: Mapping[str, Any] | None,
    local_results: Sequence[Mapping[str, Any]],
) -> None:
    """Rebuild from the report's declared classes; original headings are not in the report."""
    policy = hierarchy["unit_weight_policy"]
    profile = {
        "profile_version": hierarchy["profile_version"],
        "profile_id": hierarchy["profile_id"],
        "local_reducer": hierarchy["local_reducer"],
        "global_weight": hierarchy["global_component"]["requested_weight"],
        "local_weight": hierarchy["local_component"]["requested_weight"],
        "unfinished_unit_ids": policy["unfinished_unit_ids"],
        "unfinished_unit_weight": policy["unfinished_unit_weight"],
        "prologue_epilogue_weight": policy["prologue_epilogue_weight"],
    }
    # The producer only tests for a prologue/epilogue prefix. Replay that
    # classification without inferring it from a possibly edited display label.
    expected = compute_hierarchical_score(
        profile, global_result=global_result, local_results=local_results,
        unit_headings={unit: "prologue" for unit in policy["prologue_epilogue_unit_ids"]},
    )
    assert expected is not None
    if hierarchy["score"] != expected["score"] or policy != expected["unit_weight_policy"]:
        raise HBQError("Hierarchical score or unit policy differs from the supplied results")
    for key in ("global_component", "local_component"):
        saved, rebuilt = hierarchy[key], expected[key]
        if saved["score"] != rebuilt["score"] or round(saved["effective_weight"], 12) != rebuilt["effective_weight"]:
            raise HBQError(f"Hierarchical {key} differs from the supplied results")
    local = hierarchy["local_component"]
    rebuilt = expected["local_component"]
    if (local.get("selected_weakest_unit_id") != rebuilt["selected_weakest_unit_id"]
            or local.get("trimmed_tail") != rebuilt["trimmed_tail"]):
        validate_hierarchical_score_provenance(hierarchy, local_results=local_results)
        raise HBQError("Hierarchical reducer metadata differs from the supplied results")
    assignments = [dict(a, effective_weight=round(a["effective_weight"], 12))
                   for a in local["unit_weight_assignments"]]
    if assignments != rebuilt["unit_weight_assignments"]:
        raise HBQError("Hierarchical assignments differ from the supplied results")


def _without_report_score_details(result: Mapping[str, Any]) -> dict[str, Any]:
    """Keep display fields out of a callback that receives normalized results."""
    base = dict(result)
    base.pop("score_status", None)
    base.pop("unobserved_bounds", None)
    if any("unobserved_bounds" in domain for domain in base.get("domains", ())):
        base["domains"] = [
            {key: value for key, value in domain.items() if key != "unobserved_bounds"}
            for domain in base["domains"]
        ]
    return base


def _finite_weight(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise HBQError(f"{label} must be a finite nonnegative number")
    weight = float(value)
    if not math.isfinite(weight) or weight < 0:
        raise HBQError(f"{label} must be a finite nonnegative number")
    return weight


def _weighted_interval(
    intervals: Sequence[Mapping[str, float]], weights: Sequence[float]
) -> dict[str, float]:
    total = sum(weights)
    if not math.isfinite(total) or total <= 0:
        raise HBQError("Score weights must have a positive finite sum")
    normalized = [weight / total for weight in weights]
    return {
        key: round(
            sum(float(interval[key]) * weight for interval, weight in zip(intervals, normalized)),
            6,
        )
        for key in ("observed", "lower", "upper")
    }


_TAIL_TRIM_TIE_RULE = "lowest observed: earliest source-order tie; highest observed: latest source-order tie"
_TAIL_TRIM_REASONS = {
    "lowest_tail": "lowest observed score; earliest source-order tie",
    "highest_tail": "highest observed score; latest source-order tie",
}


def validate_hierarchical_score_provenance(
    hierarchy: Mapping[str, Any], *, local_results: Sequence[Mapping[str, Any]]
) -> None:
    """Check that a custom composite's reducer metadata matches its local results."""

    if not isinstance(hierarchy, Mapping):
        raise HBQError("Hierarchical score provenance must be an object")
    reducer = hierarchy.get("local_reducer")
    local_component = hierarchy.get("local_component")
    if not isinstance(local_component, Mapping):
        raise HBQError("Hierarchical score provenance is missing its local component")
    assignments = local_component.get("unit_weight_assignments")
    if not isinstance(assignments, list) or len(assignments) != len(local_results):
        raise HBQError("Hierarchical score provenance must assign every local unit once")
    local_ids = [str(result.get("scope_id")) for result in local_results]
    assignment_ids = [str(item.get("unit_id")) if isinstance(item, Mapping) else "" for item in assignments]
    if assignment_ids != local_ids or len(assignment_ids) != len(set(assignment_ids)):
        raise HBQError("Hierarchical score provenance assignments must follow unique local source order")

    weakest = local_component.get("selected_weakest_unit_id")
    trimmed_tail = local_component.get("trimmed_tail")
    if reducer == "weighted_mean":
        if weakest is not None or trimmed_tail is not None:
            raise HBQError("weighted_mean provenance requires null weakest and tail-trim metadata")
        return

    positive: list[tuple[int, Mapping[str, Any], Mapping[str, Any], dict[str, float], float]] = []
    for index, (result, assignment) in enumerate(zip(local_results, assignments)):
        if not isinstance(assignment, Mapping):
            raise HBQError("Hierarchical score provenance has an invalid unit assignment")
        weight = _finite_weight(assignment.get("class_modifier"), "unit class modifier")
        if weight <= 0:
            continue
        interval = _interval(result.get("score"))
        if interval is None:
            raise HBQError(
                f"Positive unit weight requires an observed score interval for {result.get('scope_id')}"
            )
        positive.append((index, result, assignment, interval, weight))

    if reducer == "weakest_unit":
        if not isinstance(weakest, str) or not weakest or trimmed_tail is not None:
            raise HBQError("weakest_unit provenance requires a selected unit and null tail-trim metadata")
        if not positive:
            raise HBQError("weakest_unit requires a positive-weight evaluated local unit")
        selected = min(positive, key=lambda item: (item[3]["observed"], item[0]))
        if weakest != str(selected[1]["scope_id"]):
            raise HBQError("weakest_unit provenance does not match the source-order weakest local result")
        return

    if reducer != "trim_one_per_tail":
        raise HBQError("Hierarchical score provenance has an unknown local reducer")
    if weakest is not None or not isinstance(trimmed_tail, Mapping):
        raise HBQError("trim_one_per_tail provenance requires tail metadata and null weakest selection")
    if len(positive) < 3:
        raise HBQError("trim_one_per_tail requires at least three positive-weight evaluated local units")
    lowest = min(positive, key=lambda item: (item[3]["observed"], item[0]))
    highest = max(positive, key=lambda item: (item[3]["observed"], item[0]))
    retained = [item for item in positive if item[0] not in {lowest[0], highest[0]}]
    if trimmed_tail.get("eligible_unit_count") != len(positive):
        raise HBQError("Tail-trim eligible-unit count does not match the local results")
    if trimmed_tail.get("retained_unit_count") != len(retained):
        raise HBQError("Tail-trim retained-unit count must equal eligible units minus two")
    if trimmed_tail.get("tie_rule") != _TAIL_TRIM_TIE_RULE:
        raise HBQError("Tail-trim provenance has an unexpected tie rule")
    excluded = trimmed_tail.get("excluded_units")
    if not isinstance(excluded, list) or len(excluded) != 2:
        raise HBQError("Tail-trim provenance requires exactly two excluded units")
    expected_excluded = []
    for role, item in (("lowest_tail", lowest), ("highest_tail", highest)):
        source_index, result, assignment, _interval_value, _weight = item
        expected_excluded.append(
            {
                "unit_id": str(result["scope_id"]),
                "role": role,
                "weight_class": assignment.get("weight_class"),
                "source_index": source_index,
                "reason": _TAIL_TRIM_REASONS[role],
            }
        )
    if excluded != expected_excluded:
        raise HBQError("Tail-trim exclusions do not match the deterministic tails")

    retained_weight_total = sum(item[4] for item in retained)
    expected_local_interval = _weighted_interval(
        [item[3] for item in retained], [item[4] for item in retained]
    )
    actual_local_interval = local_component.get("score")
    if (
        not isinstance(actual_local_interval, Mapping)
        or any(
            isinstance(actual_local_interval.get(key), bool)
            or not isinstance(actual_local_interval.get(key), (int, float))
            or not math.isclose(
                float(actual_local_interval[key]), expected_local_interval[key], abs_tol=1e-9
            )
            for key in ("observed", "lower", "upper")
        )
    ):
        raise HBQError("Tail-trim local interval does not match the retained local results")
    retained_indices = {item[0] for item in retained}
    for index, (assignment, _result) in enumerate(zip(assignments, local_results)):
        expected_weight = (
            round(_finite_weight(assignment.get("class_modifier"), "unit class modifier") / retained_weight_total, 12)
            if index in retained_indices
            else 0.0
        )
        if assignment.get("effective_weight") != expected_weight:
            raise HBQError("Tail-trim effective local weights do not match the retained units")


def validate_hierarchical_score_profile(
    profile: Mapping[str, Any],
    *,
    unit_ids: Sequence[str],
    unit_headings: Mapping[str, str | None] | None = None,
) -> dict[str, Any]:
    """Validate an explicit profile against the exact evaluated unit IDs."""

    if not isinstance(profile, Mapping):
        raise HBQError("Hierarchical score profile must be a JSON object")
    value = deepcopy(dict(profile))
    _validate_schema(
        value,
        _schema("hbq_hierarchical_score_profile.schema.json"),
        "Hierarchical score profile",
    )
    global_weight = _finite_weight(value["global_weight"], "global_weight")
    local_weight = _finite_weight(value["local_weight"], "local_weight")
    if not math.isfinite(global_weight + local_weight) or global_weight + local_weight <= 0:
        raise HBQError("global_weight and local_weight must have a positive finite sum")
    if len(unit_ids) != len(set(unit_ids)):
        raise HBQError("Hierarchical score unit IDs must be unique")
    unfinished_unit_ids = value.get("unfinished_unit_ids", [])
    unknown_ids = sorted(set(unfinished_unit_ids) - set(unit_ids))
    if unknown_ids:
        raise HBQError(
            "Hierarchical score profile references unknown local units: " + ", ".join(unknown_ids)
        )
    unfinished_weight = _finite_weight(
        value.get("unfinished_unit_weight", 1.0), "unfinished_unit_weight"
    )
    structural_weight = _finite_weight(
        value.get("prologue_epilogue_weight", 1.0), "prologue_epilogue_weight"
    )
    if "prologue_epilogue_weight" in value and unit_headings is None:
        raise HBQError("prologue_epilogue_weight requires deterministic unit headings")
    unfinished = set(unfinished_unit_ids)
    materialized = []
    for unit_id in unit_ids:
        heading = (unit_headings or {}).get(unit_id)
        is_structural = isinstance(heading, str) and heading.casefold().startswith(
            ("prologue", "epilogue")
        )
        materialized.append(
            unfinished_weight if unit_id in unfinished else structural_weight if is_structural else 1.0
        )
    if local_weight > 0 and sum(materialized) <= 0:
        raise HBQError("Positive local_weight requires at least one positive unit weight")
    if value["local_reducer"] == "trim_one_per_tail" and sum(weight > 0 for weight in materialized) < 3:
        raise HBQError("trim_one_per_tail requires at least three positive-weight local units")
    return value


def compute_hierarchical_score(
    profile: Mapping[str, Any] | None,
    *,
    global_result: Mapping[str, Any] | None,
    local_results: Sequence[Mapping[str, Any]],
    unit_headings: Mapping[str, str | None] | None = None,
) -> dict[str, Any] | None:
    """Combine existing score intervals under an explicit deterministic profile.

    This reducer never changes the underlying results or their control states.
    Ordinary units have equal weight one.  Optional shared modifiers apply to
    explicitly declared unfinished units and deterministically recognized
    prologue/epilogue headings.  For ``weakest_unit``, zero-modifier units are
    excluded and positive modifier magnitudes do not change weakest selection.
    ``trim_one_per_tail`` is a noncanonical local summary: it removes the
    earliest lowest and latest highest observed local results before applying
    the original positive weights to the retained results.
    """

    if profile is None:
        return None
    local_ids = [str(result["scope_id"]) for result in local_results]
    value = validate_hierarchical_score_profile(
        profile, unit_ids=local_ids, unit_headings=unit_headings
    )
    global_weight = _finite_weight(value["global_weight"], "global_weight")
    local_weight = _finite_weight(value["local_weight"], "local_weight")
    top_total = global_weight + local_weight
    unfinished_unit_ids = set(value.get("unfinished_unit_ids", []))
    unfinished_weight = _finite_weight(
        value.get("unfinished_unit_weight", 1.0), "unfinished_unit_weight"
    )
    structural_weight = _finite_weight(
        value.get("prologue_epilogue_weight", 1.0), "prologue_epilogue_weight"
    )
    structural_unit_ids = {
        unit_id
        for unit_id in local_ids
        if isinstance((unit_headings or {}).get(unit_id), str)
        and str((unit_headings or {})[unit_id]).casefold().startswith(("prologue", "epilogue"))
    }
    weight_classes = [
        (
            "unfinished",
            unfinished_weight,
        )
        if unit_id in unfinished_unit_ids
        else ("prologue_epilogue", structural_weight)
        if unit_id in structural_unit_ids
        else ("ordinary", 1.0)
        for unit_id in local_ids
    ]
    materialized_weights = [modifier for _weight_class, modifier in weight_classes]
    unit_weight_total = sum(materialized_weights)
    if local_weight > 0 and (not math.isfinite(unit_weight_total) or unit_weight_total <= 0):
        raise HBQError("Positive local_weight requires at least one positive unit weight")
    effective_unit_weights = (
        [weight / unit_weight_total for weight in materialized_weights]
        if unit_weight_total > 0
        else [0.0 for _ in materialized_weights]
    )

    global_interval = _interval(global_result.get("score")) if global_result is not None else None
    if global_weight > 0 and global_interval is None:
        raise HBQError("Positive global_weight requires an observed global score interval")

    local_interval: dict[str, float] | None = None
    weakest_unit_id: str | None = None
    trimmed_tail: dict[str, Any] | None = None
    if local_weight > 0:
        positive = [
            (source_index, result, weight_classes[source_index][0], weight)
            for source_index, (result, weight) in enumerate(
                zip(local_results, materialized_weights)
            )
            if weight > 0
        ]
        intervals: list[dict[str, float]] = []
        for _source_index, result, _weight_class, _weight in positive:
            interval = _interval(result.get("score"))
            if interval is None:
                raise HBQError(
                    f"Positive unit weight requires an observed score interval for {result['scope_id']}"
                )
            intervals.append(interval)
        if value["local_reducer"] == "weighted_mean":
            local_interval = _weighted_interval(
                intervals, [weight for _source_index, _result, _weight_class, weight in positive]
            )
        elif value["local_reducer"] == "weakest_unit":
            weakest_index = min(
                range(len(positive)), key=lambda index: (intervals[index]["observed"], index)
            )
            weakest_unit_id = str(positive[weakest_index][1]["scope_id"])
            local_interval = deepcopy(intervals[weakest_index])
        else:
            if len(positive) < 3:
                raise HBQError(
                    "trim_one_per_tail requires at least three positive-weight evaluated local units"
                )
            lowest_index = min(
                range(len(positive)),
                key=lambda index: (intervals[index]["observed"], positive[index][0]),
            )
            highest_index = max(
                range(len(positive)),
                key=lambda index: (intervals[index]["observed"], positive[index][0]),
            )
            retained_indices = [
                index
                for index in range(len(positive))
                if index not in {lowest_index, highest_index}
            ]
            local_interval = _weighted_interval(
                [intervals[index] for index in retained_indices],
                [positive[index][3] for index in retained_indices],
            )
            retained_source_indices = {positive[index][0] for index in retained_indices}
            retained_weight_total = sum(positive[index][3] for index in retained_indices)
            effective_unit_weights = [
                round(weight / retained_weight_total, 12)
                if source_index in retained_source_indices
                else 0.0
                for source_index, weight in enumerate(materialized_weights)
            ]

            def excluded_unit(index: int, role: str, reason: str) -> dict[str, Any]:
                source_index, result, weight_class, _weight = positive[index]
                return {
                    "unit_id": str(result["scope_id"]),
                    "role": role,
                    "weight_class": weight_class,
                    "source_index": source_index,
                    "reason": reason,
                }

            trimmed_tail = {
                "eligible_unit_count": len(positive),
                "retained_unit_count": len(retained_indices),
                "tie_rule": (
                    "lowest observed: earliest source-order tie; "
                    "highest observed: latest source-order tie"
                ),
                "excluded_units": [
                    excluded_unit(
                        lowest_index,
                        "lowest_tail",
                        "lowest observed score; earliest source-order tie",
                    ),
                    excluded_unit(
                        highest_index,
                        "highest_tail",
                        "highest observed score; latest source-order tie",
                    ),
                ],
            }

    top_intervals: list[Mapping[str, float]] = []
    top_weights: list[float] = []
    if global_weight > 0:
        assert global_interval is not None
        top_intervals.append(global_interval)
        top_weights.append(global_weight)
    if local_weight > 0:
        assert local_interval is not None
        top_intervals.append(local_interval)
        top_weights.append(local_weight)
    score = _weighted_interval(top_intervals, top_weights)
    hierarchy = {
        "profile_version": value["profile_version"],
        "profile_id": value["profile_id"],
        "method": "weighted_global_local",
        "local_reducer": value["local_reducer"],
        "score": score,
        "global_component": {
            "score": global_interval,
            "requested_weight": global_weight,
            "effective_weight": round(global_weight / top_total, 12),
        },
        "local_component": {
            "score": local_interval,
            "requested_weight": local_weight,
            "effective_weight": round(local_weight / top_total, 12),
            "selected_weakest_unit_id": weakest_unit_id,
            "trimmed_tail": trimmed_tail,
            "unit_weight_assignments": [
                {
                    "unit_id": unit_id,
                    "weight_class": weight_class,
                    "class_modifier": weight,
                    "effective_weight": round(effective, 12),
                }
                for unit_id, (weight_class, weight), effective in zip(
                    local_ids, weight_classes, effective_unit_weights
                )
            ],
        },
        "unit_weight_policy": {
            "ordinary_unit_weight": 1.0,
            "unfinished_unit_weight": unfinished_weight,
            "unfinished_unit_ids": sorted(unfinished_unit_ids),
            "prologue_epilogue_weight": structural_weight,
            "prologue_epilogue_unit_ids": [
                unit_id for unit_id in local_ids if unit_id in structural_unit_ids
            ],
            "overlap_precedence": "unfinished_before_prologue_epilogue",
        },
        "policy": (
            "Explicit deterministic profile over existing global and local score intervals; "
            "it does not replace control states, completion handling, or underlying results."
        ),
    }
    validate_hierarchical_score_provenance(hierarchy, local_results=local_results)
    return hierarchy


def build_workflow_report(
    *,
    segmentation: Mapping[str, Any],
    route_selection: Mapping[str, Any],
    work_map: Mapping[str, Any],
    global_result: Mapping[str, Any] | None,
    local_results: Sequence[Mapping[str, Any]],
    global_bundle_id: str | None = None,
    local_bundle_id: str | None = None,
    local_bundle_mode: str = "global_fallback_mixed_or_nonchapter",
    hierarchical_score_profile: Mapping[str, Any] | None = None,
    findings: Sequence[Mapping[str, Any]] = (),
    warnings: Sequence[str] = (),
) -> dict[str, Any]:
    """Assemble and strictly validate the deterministic workflow report."""

    # Callers can assemble a report independently of the routing workflow.
    profile = route_selection["artifact_profile"]
    if any(profile.get(k) != segmentation[k] for k in ("source_sha256", "unit_count")):
        raise HBQError("Report route does not match the segmented draft")
    validate_long_form_map(work_map, segmentation=segmentation)
    plan = route_selection["sampling_plan"]
    local_unit_ids = list(plan["unit_ids"])
    units = segmentation["units"]
    excluded = [unit for unit in units if not unit["local_evaluation"]["eligible"]]
    if len(units) != segmentation["unit_count"]:
        raise HBQError("Segmentation unit count differs from its inventory")
    if excluded:
        front = excluded[0]
        if len(excluded) != 1 or front is not units[0] or front.get("kind") != "front_matter":
            raise HBQError("Only the opening front matter may be excluded from local evaluation")
        if "text" in front and _local_evaluation_metadata(front["kind"], front["text"])["eligible"]:
            raise HBQError("Substantive front matter cannot be excluded from local evaluation")
    # The original sampling limit is not part of the report. Check membership,
    # order and mode without imposing a new limit on an existing sample.
    _validate_local_plan(plan, segmentation, local_sample_limit=len(local_unit_ids))
    contract = _route_contract(route_selection, segmentation)
    local_by_id = {result["scope_id"]: deepcopy(dict(result)) for result in local_results}
    if len(local_by_id) != len(local_results):
        raise HBQError("Local results contain duplicate scope IDs")
    if set(local_by_id) != set(local_unit_ids):
        raise HBQError("Local results must cover every selected local unit exactly once")

    global_bundle_id = global_bundle_id or route_selection["selected_bundle_id"]
    local_bundle_id = local_bundle_id or global_bundle_id
    ordered_local_results = [local_by_id[unit_id] for unit_id in local_unit_ids]
    report = {
        "report_version": 1,
        "artifact": {
            "artifact_id": segmentation["artifact_id"],
            "source_sha256": segmentation["source_sha256"],
            "unit_count": segmentation["unit_count"],
        },
        "route": {
            "global_bundle_id": global_bundle_id,
            "local_bundle_id": local_bundle_id,
            "local_bundle_mode": local_bundle_mode,
            "module_ids": list(route_selection["selected_module_ids"]),
            "weighted_goal_count": len(contract["weighted_goals"]),
            "binding_requirement_count": len(contract["binding_requirements"]),
            "local_coverage_mode": route_selection["sampling_plan"]["coverage_mode"],
            "local_unit_ids": local_unit_ids,
            "non_substantive_unit_ids": [unit["unit_id"] for unit in excluded],
        },
        "completion_contract": make_completion_contract(
            route_selection["artifact_profile"]["completion_status"]
        ),
        "orientation": deepcopy(work_map["orientation"]),
        "global_result": deepcopy(dict(global_result)) if global_result is not None else None,
        "local_results": ordered_local_results,
        "hierarchical_score": compute_hierarchical_score(
            hierarchical_score_profile,
            global_result=global_result,
            local_results=ordered_local_results,
            unit_headings={unit["unit_id"]: unit["heading"] for unit in segmentation["units"]},
        ),
        "findings": [deepcopy(dict(finding)) for finding in findings],
        "warnings": list(warnings),
    }
    _validate_workflow_score_details(report)
    return report


def _md(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _markdown_text(value: Any) -> str:
    """Render untrusted free text without preserving Markdown markup or links."""

    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\\", "&#92;")
        .replace("*", "&#42;")
        .replace("_", "&#95;")
        .replace("~", "&#126;")
        .replace("[", "&#91;")
        .replace("]", "&#93;")
        .replace("(", "&#40;")
        .replace(")", "&#41;")
        .replace("!", "&#33;")
        .replace("`", "&#96;")
        .replace("/", "&#47;")
        .replace("|", "&#124;")
        .replace("@", "&#64;")
        .replace(".", "&#46;")
        .replace(":", "&#58;")
        .replace("\r", " ")
        .replace("\n", " ")
    )


def _observed_score_text(result: Mapping[str, Any]) -> str:
    score = result.get("score")
    if not isinstance(score, Mapping):
        return "Not observed"
    return f"{score['observed']:.1f}"


def _reported_score_label(result: Mapping[str, Any]) -> str:
    label = str(result["label"])
    status = result.get("score_status")
    return f"{label} (score status: {status})" if status is not None else label


def _uncertainty_bounds_text(result: Mapping[str, Any]) -> str:
    score = result.get("score") or result.get("unobserved_bounds")
    if not isinstance(score, Mapping):
        return "Not available"
    return f"{score['lower']:.1f}\u2013{score['upper']:.1f}"


def _legacy_pre_scope_compatible(report: Mapping[str, Any]) -> bool:
    """Whether a report could have been rendered before nullable coverage."""
    results = [report.get("global_result"), *report.get("local_results", [])]
    return all(
        domain.get("coverage") is not None
        for result in results if isinstance(result, Mapping)
        for domain in result.get("domains", [])
    )


def render_workflow_markdown(
    report: Mapping[str, Any], *, _legacy_pre_scope_note: bool = False
) -> str:
    """Render base results plus any explicitly requested deterministic hierarchy."""

    _validate_workflow_score_details(report)
    hierarchy = report["hierarchical_score"]
    orientation = report["orientation"]
    lines = [
        "# Long-form evaluation",
        "",
        str(orientation["premise"]),
        "",
        f"**Evaluated scope:** {orientation['evaluated_scope']}",
    ]
    if orientation["cast"]:
        lines.extend(
            [
                "",
                "## Reader orientation",
                "",
                *[f"- **{member['name']}:** {member['role']}" for member in orientation["cast"]],
            ]
        )
    lines.extend(
        [
            "",
            "## How to read the results",
            "",
            "- **Control state** reports only objective, explicit binding requirements and whether enough evidence exists to decide them. Author preferences and aesthetic goals are weighted criteria, not gates.",
            "- **Coverage** is the weighted share of applicable selected criteria that received a YES or NO verdict.",
            "- **Observed score** is the deterministic score from relevant criteria that received a YES or NO verdict.",
            "- **Uncertainty bounds** describe sensitivity to unassessed criteria; they are not a confidence interval. Historical ladder handling can make the upper bound too low when an unassessed lower threshold suppresses a higher YES.",
            "- Local unit scores are independent diagnostics. They remain separate unless an explicit hierarchical score profile is shown below.",
            (
                "- **Work-in-progress rule:** criteria that require an unavailable finished work are NOT_APPLICABLE, not failures. Craft, continuity, applicable explicit requirements, and weighted goals are still evaluated on the supplied scope."
                if report["completion_contract"]["incomplete"]
                else "- **Completion rule:** completion-dependent criteria are evaluated according to the declared completion status."
            ),
            "",
            "## Route",
            "",
            f"Whole-work bundle `{report['route']['global_bundle_id']}` with {len(report['route']['module_ids'])} selected modules, "
            f"{report['route']['weighted_goal_count']} weighted author goals, and "
            f"{report['route']['binding_requirement_count']} binding requirements.",
            *([] if _legacy_pre_scope_note else [
                "Whole-work scores and coverage apply to the selected criteria; scores from different module selections are not automatically comparable."
            ]),
            f"Local bundle `{report['route']['local_bundle_id']}`; selection mode `{report['route']['local_bundle_mode']}`.",
            f"Declared completion status: `{report['completion_contract']['completion_status']}`.",
            (
                "No local unit results were supplied; local coverage is unavailable."
                if not report["local_results"]
                else f"Local coverage is complete across all {len(report['route']['local_unit_ids'])} substantive deterministic units."
                if report["route"]["local_coverage_mode"] == "complete"
                else f"Local coverage is an explicitly bounded diagnostic sample of {len(report['route']['local_unit_ids'])} units."
            ),
        ]
    )
    if report["route"]["non_substantive_unit_ids"]:
        lines.append(
            f"{len(report['route']['non_substantive_unit_ids'])} brief non-prose front-matter unit(s) "
            "remain in the whole-work evaluation but are omitted from local diagnostics."
        )

    global_result = report["global_result"]
    if global_result is not None:
        lines.extend(
            [
                "",
                "## Whole-work result",
                "",
                "| Scope | Control state | Coverage | Observed score | Uncertainty bounds |",
                "|---|---:|---:|---:|---:|",
                f"| {_md(_reported_score_label(global_result))} | {global_result['control_state']} | "
                f"{global_result['coverage']:.1%} | {_observed_score_text(global_result)} | "
                f"{_uncertainty_bounds_text(global_result)} |",
            ]
        )
        if global_result["domains"]:
            lines.extend(
                [
                    "",
                    "### Whole-work components",
                    "",
                    "| Component | Coverage | Observed score | Uncertainty bounds |",
                    "|---|---:|---:|---:|",
                ]
            )
            for domain in global_result["domains"]:
                domain_coverage = (
                    "Not scored" if domain["coverage"] is None else f"{domain['coverage']:.1%}"
                )
                lines.append(
                    f"| {_md(domain['title'])} | {domain_coverage} | "
                    f"{_observed_score_text({'score': domain['score']})} | "
                    f"{_uncertainty_bounds_text(domain)} |"
                )
        diagnostics = global_result.get("confidence_diagnostics")
        if isinstance(diagnostics, Mapping):
            lines.extend(
                [
                    "",
                    "### Secondary confidence diagnostics",
                    "",
                    "Raw evaluator-confidence descriptives only; they are not calibration, coverage, a probability of correctness, or an input to the canonical result.",
                    "",
                    "| Role | Assessed raw weighted mean | Lower weighted median | Assessed-effective-weight share at 75% | Effective confidence mass |",
                    "|---|---:|---:|---:|---:|",
                ]
            )
            for role, aggregate in diagnostics["roles"].items():
                mean = aggregate["assessed_raw_confidence_weighted_mean"]
                median = aggregate["assessed_raw_confidence_weighted_median"]
                threshold_share = aggregate["assessed_effective_weight_threshold_shares"]["gte_0_75"]
                mass = aggregate["effective_confidence_mass"]["value"]
                lines.append(
                    f"| `{role}` | {'Not observed' if mean is None else f'{mean:.1%}'} | "
                    f"{'Not observed' if median is None else f'{median:.1%}'} | "
                    f"{'Not observed' if threshold_share is None else f'{threshold_share:.1%}'} | "
                    f"{'Not observed' if mass is None else f'{mass:.1%}'} |"
                )
            calibration = diagnostics["calibration"]
            lines.extend(
                [
                    "",
                    "Threshold shares are assessed-effective-weight shares; the lower weighted median selects "
                    "the lower confidence at an exact-half tie. Effective confidence mass is confidence-weighted "
                    "applicable question weight, not coverage. "
                    f"Calibration is `{_markdown_text(calibration['status'])}`: "
                    f"{_markdown_text(calibration['reason'])}",
                ]
            )

    if report["local_results"]:
        lines.extend(
            [
                "",
                "## Local units",
                "",
                "| Unit | Control state | Coverage | Observed score | Uncertainty bounds |",
                "|---|---:|---:|---:|---:|",
            ]
        )
        for result in report["local_results"]:
            lines.append(
                f"| {_md(_reported_score_label(result))} | {result['control_state']} | "
                f"{result['coverage']:.1%} | {_observed_score_text(result)} | "
                f"{_uncertainty_bounds_text(result)} |"
            )

    hierarchical = report["hierarchical_score"]
    if hierarchical is not None:
        global_component = hierarchical["global_component"]
        local_component = hierarchical["local_component"]
        lines.extend(
            [
                "",
                "## Hierarchical score (explicit profile)",
                "",
                f"Profile `{hierarchical['profile_id']}` combines existing intervals only; it makes no model call and does not replace control states, completion handling, or the underlying whole-work and local results.",
                f"Local reducer: `{hierarchical['local_reducer']}`.",
                "",
                "| Result | Observed score | Uncertainty bounds |",
                "|---|---:|---:|",
                f"| Hierarchical score | {_observed_score_text({'score': hierarchical['score']})} | {_uncertainty_bounds_text({'score': hierarchical['score']})} |",
                "",
                "| Component | Requested weight | Effective weight | Observed score | Uncertainty bounds |",
                "|---|---:|---:|---:|---:|",
                f"| Whole work | {global_component['requested_weight']:.6g} | {global_component['effective_weight']:.1%} | {_observed_score_text(global_component)} | {_uncertainty_bounds_text(global_component)} |",
                f"| Local `{hierarchical['local_reducer']}` | {local_component['requested_weight']:.6g} | {local_component['effective_weight']:.1%} | {_observed_score_text(local_component)} | {_uncertainty_bounds_text(local_component)} |",
                "",
                "Ordinary units have equal weight 1. Shared unfinished and prologue/epilogue modifiers are normalized over the evaluated local units.",
                "",
                "| Unit ID | Weight class | Class modifier | Effective local weight |",
                "|---|---|---:|---:|",
            ]
        )
        for unit_weight in local_component["unit_weight_assignments"]:
            lines.append(
                f"| `{unit_weight['unit_id']}` | `{unit_weight['weight_class']}` | {unit_weight['class_modifier']:.6g} | {unit_weight['effective_weight']:.1%} |"
            )
        trimmed_tail = local_component.get("trimmed_tail")
        if isinstance(trimmed_tail, Mapping):
            excluded = "; ".join(
                f"`{_md(item['unit_id'])}` ({_md(item['role'])}: {_md(item['reason'])})"
                for item in trimmed_tail["excluded_units"]
            )
            lines.extend(
                [
                    "",
                    "Tail trim is a noncanonical local summary: "
                    f"{trimmed_tail['eligible_unit_count']} eligible units, "
                    f"{trimmed_tail['retained_unit_count']} retained. Excluded {excluded}. "
                    f"Tie rule: {trimmed_tail['tie_rule']}.",
                ]
            )
        if local_component["selected_weakest_unit_id"] is not None:
            lines.extend(
                [
                    "",
                    f"Weakest-unit selection: `{local_component['selected_weakest_unit_id']}`. Positive class modifiers include a unit; their magnitude does not alter weakest-unit selection.",
                ]
            )

    if report["findings"]:
        lines.extend(["", "## Findings", ""])
        for finding in report["findings"]:
            references = ", ".join(f"`{_md(reference)}`" for reference in finding["evidence_refs"])
            criteria = ", ".join(f"`{_md(criterion)}`" for criterion in finding["criterion_ids"])
            lines.append(f"### {_md(finding['kind'].replace('_', ' ').title())}: {_md(finding['finding'])}")
            lines.append("")
            lines.append(str(finding["why_it_matters"]))
            if references:
                lines.append(f" Evidence: {references}.")
            if criteria:
                lines.append(f" Criteria: {criteria}.")
            lines.append("")
    if report["warnings"]:
        lines.extend(["## Limitations", "", *[f"- {warning}" for warning in report["warnings"]], ""])
    return "\n".join(lines).rstrip() + "\n"


def _validate_chart_result(result: Mapping[str, Any]) -> None:
    """Standalone chart rows may lack the full workflow envelope."""
    score = result.get("score")
    if score is not None and _interval(score) is None:
        raise HBQError("Chart score requires numeric lower, observed and upper values")
    if "unobserved_bounds" in result:
        bounds = result["unobserved_bounds"]
        if (score is not None or not isinstance(bounds, Mapping)
                or set(bounds) != {"lower", "upper"}
                or _bounds_without_observation(dict(bounds, observed=None)) is None):
            raise HBQError("Chart unobserved bounds require an absent score and ordered bounds within 0..100")
    control = result.get("control_state")
    if "control_state" in result and (not isinstance(control, str) or control not in _SCORE_STATUSES):
        raise HBQError("Unknown chart control state")
    if "score_status" in result:
        _validate_score_status(control, result["score_status"], score)


def render_chapter_comparison_svg(
    series: Sequence[Mapping[str, Any]], *, title: str = "Chapter-by-chapter comparison", width: int = 960,
    _legacy_unqualified: bool = False,
) -> str:
    """Render grouped local-score bars; no cross-unit aggregate is computed."""

    if not series:
        raise HBQError("At least one score series is required")
    names: list[str] = []
    by_name: list[dict[str, Mapping[str, Any]]] = []
    labels: list[str] = []
    comparison = len(series) > 1 and not _legacy_unqualified
    for item in series:
        name = str(item.get("name", "")).strip()
        results = item.get("results")
        if not name or not isinstance(results, Sequence) or isinstance(results, (str, bytes)):
            raise HBQError("Each chart series needs a name and a results array")
        if comparison and name in names:
            raise HBQError("Chapter comparison needs distinct series names")
        names.append(name)
        indexed: dict[str, Mapping[str, Any]] = {}
        for result in results:
            if not isinstance(result, Mapping) or not isinstance(result.get("label"), str):
                raise HBQError("Each chart result needs a label")
            label = result["label"]
            if comparison and not label.strip():
                raise HBQError("Chapter comparison needs nonblank labels")
            if label in indexed:
                raise HBQError(f"Chart series {name!r} repeats label {label!r}")
            _validate_chart_result(result)
            indexed[label] = result
            if label not in labels:
                labels.append(label)
        by_name.append(indexed)

    left = 180
    right = 70
    top = 96 if comparison else 72
    def qualification(result: Mapping[str, Any]) -> str:
        if _legacy_unqualified:
            return ""
        status = result.get("score_status") or result.get("control_state")
        return "" if status in (None, "VALID", "SCORED") else str(status)

    stride = 38 if any(qualification(r) for group in by_name for r in group.values()) else 22
    row_height = stride * len(series) + 12
    height = top + len(labels) * row_height + 72
    chart_width = width - left - right
    colors = ("#2563eb", "#d97706", "#059669", "#7c3aed", "#dc2626")
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        '<desc id="desc">Independent unit scores with uncertainty intervals. No chapter average is calculated.</desc>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="20" y="30" font-family="sans-serif" font-size="20" font-weight="700" fill="#111827">{escape(title)}</text>',
    ]
    if comparison:
        supplied = set.intersection(*(set(group) for group in by_name))
        observed = sum(all(isinstance(group[label].get("score"), Mapping) for group in by_name)
                       for label in supplied)
        parts.append(
            f'<text x="20" y="78" font-family="sans-serif" font-size="12" fill="#374151">'
            f'Across all drafts: {observed} of {len(labels)} labels scored, {len(supplied)} supplied. '
            'Check that matching labels refer to corresponding passages.</text>'
        )
    legend_x = 20
    for index, name in enumerate(names):
        color = colors[index % len(colors)]
        parts.extend(
            [
                f'<rect x="{legend_x}" y="44" width="12" height="12" rx="2" fill="{color}"/>',
                f'<text x="{legend_x + 18}" y="55" font-family="sans-serif" font-size="12" fill="#374151">{escape(name)}</text>',
            ]
        )
        legend_x += 24 + len(name) * 8
    for tick in range(0, 101, 20):
        x = left + chart_width * tick / 100
        parts.extend(
            [
                f'<line x1="{x:.1f}" y1="{top - 8}" x2="{x:.1f}" y2="{height - 44}" stroke="#e5e7eb"/>',
                f'<text x="{x:.1f}" y="{height - 24}" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#6b7280">{tick}</text>',
            ]
        )
    for row, label in enumerate(labels):
        y0 = top + row * row_height
        parts.append(
            f'<text x="{left - 12}" y="{y0 + row_height / 2:.1f}" text-anchor="end" dominant-baseline="middle" font-family="sans-serif" font-size="12" fill="#111827">{escape(label)}</text>'
        )
        for index, indexed in enumerate(by_name):
            result = indexed.get(label)
            bar_y = y0 + 6 + index * stride
            if comparison and (result is None or not isinstance(result.get("score"), Mapping)):
                parts.append(
                    f'<rect x="{left - 9}" y="{bar_y + 2}" width="6" height="10" fill="{colors[index % len(colors)]}"/>'
                )
            if result is None:
                if comparison:
                    parts.append(
                        f'<text x="{left + 4}" y="{bar_y + 11}" font-family="sans-serif" font-size="12" fill="#6b7280">Not supplied</text>'
                    )
                continue
            status = qualification(result)
            if status:
                parts.append(
                    f'<text x="{left + 4}" y="{bar_y + 29}" font-family="sans-serif" font-size="11" fill="#92400e">{escape(status)}</text>'
                )
            if not isinstance(result.get("score"), Mapping):
                if not _legacy_unqualified:
                    note = "Not observed"
                    if result.get("unobserved_bounds") is not None:
                        note += " · bounds " + _uncertainty_bounds_text(result)
                    parts.append(
                        f'<text x="{left + 4}" y="{bar_y + 11}" font-family="sans-serif" font-size="12" fill="#374151">{escape(note)}</text>'
                    )
                continue
            score = result["score"]
            observed = float(score["observed"])
            lower = float(score["lower"])
            upper = float(score["upper"])
            bar_width = chart_width * observed / 100
            lower_x = left + chart_width * lower / 100
            upper_x = left + chart_width * upper / 100
            color = colors[index % len(colors)]
            parts.extend(
                [
                    f'<rect x="{left}" y="{bar_y}" width="{bar_width:.1f}" height="14" rx="2" fill="{color}" opacity="0.82"/>',
                    f'<line x1="{lower_x:.1f}" y1="{bar_y + 7}" x2="{upper_x:.1f}" y2="{bar_y + 7}" stroke="#111827" stroke-width="1.5"/>',
                    f'<line x1="{lower_x:.1f}" y1="{bar_y + 3}" x2="{lower_x:.1f}" y2="{bar_y + 11}" stroke="#111827"/>',
                    f'<line x1="{upper_x:.1f}" y1="{bar_y + 3}" x2="{upper_x:.1f}" y2="{bar_y + 11}" stroke="#111827"/>',
                    f'<text x="{min(left + bar_width + 5, width - 38):.1f}" y="{bar_y + 11}" font-family="sans-serif" font-size="10" fill="#111827">{observed:.1f}</text>',
                ]
            )
    parts.append(
        f'<text x="{left}" y="{height - 6}" font-family="sans-serif" font-size="11" fill="#6b7280">Bars are independent local diagnostics; whiskers show non-statistical uncertainty bounds.</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def render_local_scores_svg(
    report: Mapping[str, Any], *, title: str = "Local score profile", _legacy_unqualified: bool = False
) -> str:
    """Render the local results from one validated workflow report."""

    _validate_workflow_score_details(report)
    results = report["local_results"]
    labels = [result["label"] for result in results]
    if len(set(labels)) != len(labels):
        # Repeated printed chapter names are valid (for example numbering
        # restarts in a later part). Disambiguate only this single-work chart;
        # keep report labels and multi-series alignment semantics unchanged.
        results = [{**result, "label": f"Local {i}: {result['label']}"}
                   for i, result in enumerate(results, 1)]
    return render_chapter_comparison_svg(
        [{"name": report["artifact"]["artifact_id"], "results": results}], title=title,
        _legacy_unqualified=_legacy_unqualified,
    )


def build_route_sample(text: str, *, limit: int = 12000) -> dict[str, Any]:
    """Build a bounded, auditable start/middle/end routing sample.

    The excerpt budget counts only source characters.  Explicit JSON metadata
    separators prevent adjacent excerpts from being mistaken for contiguous
    source and bind every excerpt to its original half-open character span.
    """

    if not isinstance(text, str) or not text:
        raise HBQError("Route sample source must be a non-empty string")
    if limit < 1:
        raise HBQError("Route sample limit must be positive")

    if len(text) <= limit:
        spans = [("complete", 0, len(text))]
    else:
        sizes = [limit // 3, limit // 3, limit - 2 * (limit // 3)]
        candidates = [
            ("start", 0, sizes[0]),
            ("middle", max(0, (len(text) - sizes[1]) // 2), 0),
            ("end", max(0, len(text) - sizes[2]), 0),
        ]
        candidates[1] = (candidates[1][0], candidates[1][1], candidates[1][1] + sizes[1])
        candidates[2] = (candidates[2][0], candidates[2][1], len(text))
        # Very small budgets can create empty or overlapping candidates.  Keep
        # the first occurrence of each source character and preserve order.
        spans = []
        covered_end = -1
        for label, start, end in candidates:
            start = max(start, covered_end)
            if end > start:
                spans.append((label, start, end))
                covered_end = end

    excerpts: list[dict[str, Any]] = []
    rendered: list[str] = []
    for label, start, end in spans:
        excerpt = text[start:end]
        record = {
            "label": label,
            "span": {"start": start, "end": end},
            "char_count": len(excerpt),
            "sha256": _sha256_text(excerpt),
        }
        excerpts.append(record)
        rendered.append(
            f"<<<HBQ-RS ROUTE EXCERPT {json.dumps(record, sort_keys=True, separators=(',', ':'))}>>>\n"
        )
        rendered.append(excerpt)
        if not excerpt.endswith("\n"):
            rendered.append("\n")
        rendered.append("<<<END HBQ-RS ROUTE EXCERPT>>>\n")
    sample_text = "".join(rendered)
    return {
        "sample_version": 1,
        "source_sha256": _sha256_text(text),
        "excerpt_char_count": sum(item["char_count"] for item in excerpts),
        "rendered_char_count": len(sample_text),
        "sha256": _sha256_text(sample_text),
        "excerpts": excerpts,
        "text": sample_text,
    }


def _default_route_sample(text: str, limit: int = 12000) -> str:
    return build_route_sample(text, limit=limit)["text"]


def _validate_source_excerpts(
    contract: Mapping[str, Any], *, driving_prompt: str, project_context: str
) -> None:
    pools = {
        "driving_prompt": (driving_prompt,),
        "explicit_user_requirement": (driving_prompt, project_context),
        "formal_specification": (driving_prompt, project_context),
        "user_preference": (driving_prompt, project_context),
    }
    items = [
        *contract["preferences"],
        *contract["priorities"],
        *contract["weighted_goals"],
        *contract["binding_requirements"],
    ]
    for item in items:
        source = item["source"]
        excerpt = source["exact_excerpt"]
        if not any(excerpt in pool for pool in pools[source["kind"]]):
            raise HBQError(
                f"Task contract source excerpt {source['reference']!r} is not present in its declared input"
            )


def run_longform_workflow(
    *,
    text: str,
    artifact_id: str,
    modules: Sequence[dict[str, Any]],
    bundles: Sequence[dict[str, Any]],
    artifact_kind: str,
    declared_scope: str,
    completion_status: str,
    route_selector: RouteSelector,
    map_builder: MapBuilder,
    evaluator: Evaluator,
    synthesizer: Synthesizer | None = None,
    driving_prompt: str = "",
    project_context: str = "",
    sample_text: str | None = None,
    local_sample_limit: int | None = None,
    local_bundle_id: str | None = None,
    hierarchical_score_profile: Mapping[str, Any] | None = None,
    selector_policy: str | None = None,
) -> dict[str, Any]:
    """Run the complete transport-neutral long-form workflow.

    Callback contracts:

    * ``route_selector(request)`` returns an HBQ route-selection object.
    * ``map_builder(request)`` returns an HBQ long-form map.
    * ``evaluator(request)`` receives ``scope_kind`` (``global`` or ``local``),
      route, map, and task contract.  Local requests include exact unit text;
      the global request includes the complete source as ordered units rather
      than one undifferentiated string.  It returns either an HBQ score report
      or the normalized ``result`` shape from the workflow schema.
    * ``synthesizer(request)`` optionally returns exactly ``findings`` and
      ``warnings`` arrays.  It receives no raw source text.

    Provider adapters remain responsible for disclosure, transport, retries,
    response-schema enforcement, and provenance.  This function validates each
    semantic boundary and never averages local scores.  Local evaluation covers
    every deterministic unit unless the caller explicitly supplies
    ``local_sample_limit``.
    """

    from .selector_integrity import resolve_selector_policy, admit_bundle_selectors
    selector_policy, _ = resolve_selector_policy(selector_policy)
    for selector_bundle in bundles:
        admit_bundle_selectors(modules, selector_bundle, selector_policy)
    segmentation = segment_longform(text, artifact_id=artifact_id)
    routed_sample = sample_text if sample_text is not None else _default_route_sample(text)
    route_request = make_route_request(
        segmentation,
        modules,
        bundles,
        artifact_kind=artifact_kind,
        declared_scope=declared_scope,
        completion_status=completion_status,
        driving_prompt=driving_prompt,
        project_context=project_context,
        sample_text=routed_sample,
        local_sample_limit=local_sample_limit,
    )
    selected = route_selector(route_request)
    if not isinstance(selected, Mapping):
        raise HBQError("Route selector must return a JSON object")
    if local_sample_limit is None:
        selected = complete_local_evaluation_plan(selected, segmentation)
    route = validate_route_selection(
        selected,
        segmentation=segmentation,
        modules=modules,
        bundles=bundles,
        local_sample_limit=local_sample_limit,
        expected_completion_status=completion_status,
    )
    _validate_source_excerpts(
        route["task_contract"],
        driving_prompt=driving_prompt,
        project_context=project_context,
    )

    mapped = map_builder(make_map_request(segmentation, route))
    if not isinstance(mapped, Mapping):
        raise HBQError("Map builder must return a JSON object")
    work_map = validate_long_form_map(mapped, segmentation=segmentation)
    local_bundle_plan = resolve_local_bundle_plan(
        bundles=bundles,
        global_bundle_id=route["selected_bundle_id"],
        artifact_kind=artifact_kind,
        segmentation=segmentation,
        explicit_local_bundle_id=local_bundle_id,
    )
    bundle_index = index_bundles(bundles)
    local_bundle = bundle_index[local_bundle_plan["local_bundle_id"]]
    common = {
        "request_version": 1,
        "artifact_id": artifact_id,
        "task_contract": deepcopy(route["task_contract"]),
        "long_form_map": deepcopy(work_map),
    }

    global_raw = evaluator(
        {
            **common,
            "bundle_id": route["selected_bundle_id"],
            "module_ids": deepcopy(route["selected_module_ids"]),
            "scope_kind": "global",
            "scope_id": "work",
            "scope_label": "Whole work",
            "units": deepcopy(segmentation["units"]),
        }
    )
    if not isinstance(global_raw, Mapping):
        raise HBQError("Evaluator must return a JSON object for the whole-work pass")
    global_result = normalize_score_result(global_raw, scope_id="work", label="Whole work")
    global_report_result = _report_score_result(global_result, global_raw)

    unit_by_id = {unit["unit_id"]: unit for unit in segmentation["units"]}
    local_results: list[dict[str, Any]] = []
    local_report_results: list[dict[str, Any]] = []
    for unit_id in route["sampling_plan"]["unit_ids"]:
        unit = unit_by_id[unit_id]
        label = unit["heading"] or f"Unit {unit['ordinal']}"
        local_raw = evaluator(
            {
                **common,
                "bundle_id": local_bundle_plan["local_bundle_id"],
                "module_ids": deepcopy(
                    route["selected_module_ids"]
                    if local_bundle_plan["local_bundle_id"] == route["selected_bundle_id"]
                    else local_bundle["module_ids"]
                ),
                "scope_kind": "local",
                "scope_id": unit_id,
                "scope_label": label,
                "source_text": unit["text"],
                "unit": deepcopy(unit),
            }
        )
        if not isinstance(local_raw, Mapping):
            raise HBQError(f"Evaluator must return a JSON object for {unit_id}")
        local_result = normalize_score_result(local_raw, scope_id=unit_id, label=label)
        local_results.append(local_result)
        local_report_results.append(_report_score_result(local_result, local_raw))

    findings: Sequence[Mapping[str, Any]] = ()
    warnings: list[str] = list(work_map["limitations"])
    if synthesizer is not None:
        synthesis = synthesizer(
            {
                "request_version": 1,
                "artifact_id": artifact_id,
                "route": deepcopy(route),
                "long_form_map": deepcopy(work_map),
                "global_result": deepcopy(_without_report_score_details(global_result)),
                "local_results": [deepcopy(_without_report_score_details(result)) for result in local_results],
            }
        )
        if not isinstance(synthesis, Mapping) or set(synthesis) != {"findings", "warnings"}:
            raise HBQError("Synthesizer must return exactly findings and warnings arrays")
        if not isinstance(synthesis["findings"], Sequence) or isinstance(synthesis["findings"], (str, bytes)):
            raise HBQError("Synthesizer findings must be an array")
        if not isinstance(synthesis["warnings"], Sequence) or isinstance(synthesis["warnings"], (str, bytes)):
            raise HBQError("Synthesizer warnings must be an array")
        findings = synthesis["findings"]
        warnings.extend(str(warning) for warning in synthesis["warnings"])

    report = build_workflow_report(
        segmentation=segmentation,
        route_selection=route,
        work_map=work_map,
        global_result=global_result,
        local_results=local_results,
        global_bundle_id=local_bundle_plan["global_bundle_id"],
        local_bundle_id=local_bundle_plan["local_bundle_id"],
        local_bundle_mode=local_bundle_plan["local_bundle_mode"],
        hierarchical_score_profile=hierarchical_score_profile,
        findings=findings,
        warnings=warnings,
    )
    report = _report_with_score_details(report, global_report_result, local_report_results)
    return {
        "segmentation": segmentation,
        "route_selection": route,
        "local_bundle_plan": local_bundle_plan,
        "long_form_map": work_map,
        "report": report,
        "markdown": render_workflow_markdown(report),
        "svg": render_local_scores_svg(report),
    }
