"""Local checks for the layout and literal sequence of two poem conventions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any


_CONVENTIONS = {
    "villanelle": "traditional_exact_full_line_refrains_v1",
    "sestina": "traditional_literal_end_words_sestets_only_v1",
}
_SIZES = {"villanelle": (3, 3, 3, 3, 3, 4), "sestina": (6, 6, 6, 6, 6, 6, 3)}
# Each tuple is (zero-based stanza, line within stanza, refrain index).
_REFRAIN_SLOTS = ((1, 2, 0), (2, 2, 1), (3, 2, 0), (4, 2, 1), (5, 2, 0), (5, 3, 1))
_END_WORD_ORDER = ("123456", "615243", "364125", "532614", "451362", "246531")
_END_WORD = re.compile(r"(?:^| )([A-Za-z]+)[.!?,;:\-—]*\Z")


def _validate_stanzas(stanzas: Any) -> None:
    if not isinstance(stanzas, (list, tuple)):
        raise ValueError("stanzas must be an array of stanza arrays")
    for stanza_number, stanza in enumerate(stanzas, 1):
        if not isinstance(stanza, (list, tuple)):
            raise ValueError(f"stanza {stanza_number} must be an array of lines")
        for line_number, line in enumerate(stanza, 1):
            label = f"stanza {stanza_number}, line {line_number}"
            if not isinstance(line, str) or not line or line.splitlines() != [line]:
                raise ValueError(f"{label} must be one nonempty text line")
            if line.strip() != line:
                raise ValueError(f"{label} must not have leading or trailing whitespace")
            try:
                line.encode("utf-8")
            except UnicodeEncodeError as error:
                raise ValueError(f"{label} contains invalid Unicode") from error


def _location(sizes: tuple[int, ...], stanza: int, line: int) -> dict[str, int]:
    return {"stanza": stanza + 1, "line_in_stanza": line + 1, "verse_line": sum(sizes[:stanza]) + line + 1}


def _unassessed(reason: str, locations: list[dict[str, int]] | None = None) -> dict[str, Any]:
    return {"status": "unassessed", "reason": reason, "locations": locations or []}


def _end_word(line: str) -> str | None:
    match = _END_WORD.search(line)
    return match[1].lower() if match else None


def check_form(stanzas: Any, *, form: str, convention: str) -> dict[str, Any]:
    """Return separate layout and sequence findings for structured verse lines.

    Invalid input raises ValueError. Unknown conventions, undistinguishable
    anchors and unsupported tokenization are unassessed, not sequence defects.
    """
    if not isinstance(form, str) or not form.strip() or not isinstance(convention, str) or not convention.strip():
        raise ValueError("form and convention must be explicit, nonempty strings")
    _validate_stanzas(stanzas)
    result: dict[str, Any] = {"schema_version": 1, "form": form, "convention": convention}
    if _CONVENTIONS.get(form) != convention:
        reason = "unsupported_form" if form not in _CONVENTIONS else "unsupported_convention"
        return {**result, "layout": _unassessed(reason), "sequence": _unassessed(reason)}

    sizes = _SIZES[form]
    observed = [len(stanza) for stanza in stanzas]
    layout_matches = observed == list(sizes)
    result["layout"] = {
        "status": "match" if layout_matches else "mismatch",
        "expected_stanza_sizes": list(sizes),
        "observed_stanza_sizes": observed,
    }
    if not layout_matches:
        return {**result, "sequence": _unassessed("layout_mismatch")}

    if form == "villanelle":
        anchors = (stanzas[0][0], stanzas[0][2])
        if anchors[0] == anchors[1]:
            return {**result, "sequence": _unassessed("ambiguous_anchors", [_location(sizes, 0, line) for line in (0, 2)])}
        comparisons = ((s, line, anchors[index], stanzas[s][line]) for s, line, index in _REFRAIN_SLOTS)
    else:
        words = [[_end_word(line) for line in stanza] for stanza in stanzas[:6]]
        unknown = [_location(sizes, s, line) for s, row in enumerate(words) for line, word in enumerate(row) if word is None]
        if unknown:
            return {**result, "sequence": _unassessed("unsupported_end_word", unknown)}
        anchors = words[0]
        duplicates = [_location(sizes, 0, line) for line, word in enumerate(anchors) if anchors.count(word) > 1]
        if duplicates:
            return {**result, "sequence": _unassessed("ambiguous_anchors", duplicates)}
        comparisons = (
            (s, line, anchors[int(index) - 1], words[s][line])
            for s, row in enumerate(_END_WORD_ORDER) for line, index in enumerate(row)
        )
    mismatches = [
        {**_location(sizes, s, line), "expected": expected, "observed": actual}
        for s, line, expected, actual in comparisons if expected != actual
    ]
    return {**result, "sequence": {"status": "mismatch" if mismatches else "match", "mismatches": mismatches}}


def _parse_text(text: str) -> list[list[str]]:
    lines = text.replace("\r\n", "\n").removesuffix("\n").split("\n")
    stanzas: list[list[str]] = [[]]
    for number, line in enumerate(lines, 1):
        if not line:
            if not stanzas[-1] or number == len(lines):
                raise ValueError(f"empty stanza at text line {number}")
            stanzas.append([])
        else:
            if line.splitlines() != [line]:
                raise ValueError(f"unsupported line separator at text line {number}; use LF or CRLF")
            if not line.strip():
                raise ValueError(f"whitespace-only text line {number}; use an empty line to separate stanzas")
            stanzas[-1].append(line)
    return stanzas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--form", required=True, help="villanelle or sestina")
    parser.add_argument("--convention", required=True, help="exact convention identifier")
    parser.add_argument("--text", action="store_true", help="read plain text with stanzas separated by an empty line")
    parser.add_argument("stanzas", help="UTF-8 input file (JSON by default), or - for stdin")
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.buffer.read() if args.stanzas == "-" else Path(args.stanzas).read_bytes()
        decoded = raw.decode("utf-8-sig")
        stanzas = _parse_text(decoded) if args.text else json.loads(decoded)
        result = check_form(stanzas, form=args.form, convention=args.convention)
    except json.JSONDecodeError as error:
        parser.exit(2, f"Invalid JSON at line {error.lineno}, column {error.colno}\n")
    except UnicodeDecodeError:
        parser.exit(2, "Stanza input must be UTF-8\n")
    except RecursionError:
        parser.exit(2, "Stanza JSON is too deeply nested\n")
    except (OSError, ValueError) as error:
        parser.exit(2, f"Invalid stanza input: {error}\n")
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    statuses = (result["layout"]["status"], result["sequence"]["status"])
    if "mismatch" in statuses:
        return 1
    return 3 if "unassessed" in statuses else 0


if __name__ == "__main__":
    raise SystemExit(main())
