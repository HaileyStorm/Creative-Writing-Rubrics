"""Opt-in whitespace grounding with separate exact-literal source locations."""
from __future__ import annotations

from typing import Any

from .quote_grounding_v2 import ground_hbq_quote as _ground_v2

__all__ = ["POLICY", "ground_hbq_quote"]
POLICY = "hbq_unicode_whitespace_and_literal_offsets_v3"


def ground_hbq_quote(
    quote: str, *, artifact_text: str, context_text: str = ""
) -> dict[str, Any]:
    """Return v2 normalized spans plus every overlapping exact-literal span.

    Both match lists refer to unchanged, separately searched source scopes.
    ``matches`` and ``span_status`` retain v2's whitespace-normalized semantics;
    ``literal_matches`` and ``literal_span_status`` describe exact occurrences.
    Offsets are zero-based, half-open Unicode codepoint and UTF-8 byte positions.
    Blank quotes remain rejected. This is neither evidence admission nor scoring.
    """
    result = _ground_v2(quote, artifact_text=artifact_text, context_text=context_text)
    result["policy"] = POLICY
    literal_matches: list[dict[str, Any]] = []
    if result["state"] != "REJECTED_BLANK_QUOTE":
        for scope, text in (("artifact", artifact_text), ("context", context_text)):
            offset = 0
            position = text.find(quote, offset)
            if position < 0:
                continue
            byte_offsets = [0]
            for char in text:
                byte_offsets.append(byte_offsets[-1] + len(char.encode("utf-8")))
            while position >= 0:
                end = position + len(quote)
                literal_matches.append({
                    "scope": scope,
                    "char_start": position,
                    "char_end": end,
                    "utf8_byte_start": byte_offsets[position],
                    "utf8_byte_end": byte_offsets[end],
                    "raw_span": quote,
                    "raw_span_sha256": result["quote_sha256"],
                    "match_kind": "literal_exact",
                    "offset_convention": "zero-based half-open in original scope",
                })
                position = text.find(quote, position + 1)
    result["literal_matches"] = literal_matches
    result["literal_match_count"] = len(literal_matches)
    result["literal_span_status"] = (
        "not_found" if not literal_matches else
        "unique" if len(literal_matches) == 1 else
        "ambiguous_all_locations_retained_no_choice"
    )
    return result