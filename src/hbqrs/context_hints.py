"""Suggest optional task context for some unassessed score criteria.

This is a descriptive aid over an existing score report. It does not infer why
the judge could not assess a criterion, change a verdict, or launch grading.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from .core import HBQError
from .decision_readiness import decision_readiness

POLICY = "optional_unassessed_context_hints_v1"

_AUDIENCE = frozenset({
    "core.audience_and_purpose_fit.complexity", "core.audience_and_purpose_fit.tone",
    "core.audience_and_purpose_fit.explanation", "core.audience_and_purpose_fit.intensity",
    "core.audience_and_purpose_fit.vocabulary", "core.audience_and_purpose_fit.length",
    "core.audience_and_purpose_fit.genre_signals", "core.audience_and_purpose_fit.use_context",
})
_SCOPE = frozenset({"core.length_and_scope_fit.operation", "core.length_and_scope_fit.no_padding"})


def context_hints(report: Mapping[str, Any]) -> dict[str, Any]:
    """Identify questions for which known task context may be useful.

    The hints are keyed to unassessed question IDs, not a diagnosis of missing
    context. Existing context may already be sufficient, and a later judge may
    still be unable to assess a criterion. Never invent absent task details.
    """
    readiness = decision_readiness(report)
    ids = {item["question_id"] for item in readiness["positive"]["unassessed_items"]}
    hints = []
    for label, candidates, suggestion in (
        ("audience_and_use", _AUDIENCE,
         "If known, supply the intended reader, venue, use or delivery context."),
        ("length_and_operation", _SCOPE,
         "If known, supply the requested operation, workflow stage or length constraint."),
    ):
        matching = sorted(ids & candidates)
        if matching:
            hints.append({"kind": label, "question_ids": matching, "suggestion": suggestion})
    return {
        "policy": POLICY, "artifact_id": report["artifact_id"], "hints": hints,
        "limitation": "Question IDs identify potentially useful context, not the cause of an unassessed verdict or a guarantee that more context resolves it.",
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args(argv)
    try:
        raw = args.report.read_bytes()
        output = {"report_sha256": hashlib.sha256(raw).hexdigest(),
                  **context_hints(json.loads(raw))}
    except (OSError, ValueError, HBQError) as error:
        parser.exit(2, f"context hints: {error}\n")
    print(json.dumps(output, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
