"""Opt-in word locations for inspecting visual description, not a quality score."""
from __future__ import annotations

import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re

from .core import HBQError


LANCASTER_SHA256 = "445d363fb1f9f3e50b86d88e2f46cdc9a22b5dd8a713ce4e7be2a773d57f43c5"
_WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")


class VisualAnchorLookup:
    """Load the tested English norms once, then inspect one sentence at a time."""

    def __init__(self, csv_path: str | Path):
        raw = Path(csv_path).read_bytes()
        if sha256(raw).hexdigest() != LANCASTER_SHA256:
            raise HBQError("Expected the original 39,707-word Lancaster Sensorimotor Norms CSV")
        rows = csv.DictReader(StringIO(raw.decode("utf-8-sig"), newline=""))
        self._visual = {row["Word"].casefold(): Decimal(row["Visual.mean"]) for row in rows}

    def locate(self, sentence: str) -> dict:
        """Return every tied maximum with half-open Python offsets in the original input.

        A match is a candidate to inspect, not evidence that an image is present.
        Unmatched words never compete; an empty list means no lexical coverage.
        """
        anchors = []
        best = None
        total = matched = 0
        for token in _WORD.finditer(sentence):
            total += 1
            strength = self._visual.get(token.group().replace("’", "'").casefold())
            if strength is None:
                continue
            matched += 1
            if best is None or strength > best:
                best = strength
                anchors.clear()
            if strength == best:
                anchors.append(dict(start=token.start(), end=token.end(), word=token.group()))
        return dict(policy="visual_anchor_v1", norms_sha256=LANCASTER_SHA256,
                    tokens=total, matched=matched, anchors=anchors)
