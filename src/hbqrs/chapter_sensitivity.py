"""Equal-weight local draft sensitivity, separate from report scoring."""
from collections.abc import Mapping
from fractions import Fraction
from typing import Any

from .core import HBQError, VERDICTS
from .longform import _validate_chart_result


def _chapter(row):
    if row is None:
        return 0, None, 100
    if not isinstance(row, Mapping) or "score" not in row:
        raise HBQError("Supply a chapter result with score or use None for an omitted chapter")
    _validate_chart_result(row)
    score = row["score"]
    if score is not None:
        if row.get("control_state", "VALID") != "VALID" or row.get("score_status", "SCORED") != "SCORED":
            raise HBQError("Restricted chapter scores cannot serve as observed comparisons")
        return tuple(Fraction(str(score[k])) for k in ("lower", "observed", "upper"))
    bounds = row.get("unobserved_bounds", {"lower": 0, "upper": 100})
    return Fraction(str(bounds["lower"])), None, Fraction(str(bounds["upper"]))


def chapter_difference_bounds(
    original: Mapping[str, Any], revision: Mapping[str, Any],
) -> dict[str, Any]:
    """Bound revision minus original for an explicit full roster of matched chapters.

    Keys declare correspondence, not necessarily identical printed headings.
    Include omitted chapters as None on each missing side. This cannot verify
    the caller's roster, passage correspondence or scoring conditions.
    """
    if (not isinstance(original, Mapping) or not isinstance(revision, Mapping)
            or not original or original.keys() != revision.keys()
            or any(not isinstance(k, str) or not k.strip() for k in original)):
        raise HBQError("Expected the same nonempty chapter roster with nonblank string keys")

    total = len(original)
    paired = [Fraction(), Fraction(), Fraction()]
    other = [Fraction(), Fraction()]
    matched = 0
    counts = [{"omitted": 0, "unobserved": 0} for _ in range(2)]
    for key in original:
        rows = original[key], revision[key]
        a, b = map(_chapter, rows)
        for count, row, interval in zip(counts, rows, (a, b)):
            if interval[1] is None:
                count["omitted" if row is None else "unobserved"] += 1
        low, high = b[0]-a[2], b[2]-a[0]
        if a[1] is None or b[1] is None:
            other[0] += low
            other[1] += high
        else:
            matched += 1
            paired[0] += low
            paired[1] += b[1]-a[1]
            paired[2] += high

    remaining = total-matched
    return {
        "policy": "equal_chapter_difference_bounds_v1",
        "chapters": total, "paired": matched,
        "original_missing": counts[0], "revision_missing": counts[1],
        "paired_difference": dict(zip(("lower", "observed", "upper"),
                                      (float(v/matched) for v in paired))) if matched else None,
        "remaining_mean_to_tie": float(-paired[1]/remaining) if matched and remaining else None,
        "remaining_mean_bounds": [float(v/remaining) for v in other] if remaining else None,
        "full_mean_bounds": [float((paired[0]+other[0])/total), float((paired[2]+other[1])/total)],
    }


def compare_scope_verdicts(
    original: Mapping[str, str], revision: Mapping[str, str], *,
    original_chapters: Mapping[str, Mapping[str, str]],
    revision_chapters: Mapping[str, Mapping[str, str]],
) -> dict[str, Any]:
    """Trace changes on questions assessed in both whole drafts and every supplied chapter.

    Banks map question IDs to verdict strings. The caller establishes chapter
    correspondence and compatible question meanings. Counts are not scores.
    """
    def valid_keys(bank):
        return (isinstance(bank, Mapping) and bool(bank)
                and all(isinstance(k, str) and k.strip() for k in bank))

    if (not valid_keys(original_chapters) or not valid_keys(revision_chapters)
            or original_chapters.keys() != revision_chapters.keys()):
        raise HBQError("Expected matching nonempty chapter rosters")
    chapters = {k: (bank, revision_chapters[k]) for k, bank in original_chapters.items()}
    banks = [original, revision, *original_chapters.values(), *revision_chapters.values()]
    for bank in banks:
        if not valid_keys(bank) or any(not isinstance(v, str) or v not in VERDICTS
                                       for v in bank.values()):
            raise HBQError("Expected nonempty question-to-verdict mappings")
    union = set.union(*(set(bank) for bank in banks))
    shared = set.intersection(*(set(bank) for bank in banks))
    complete = {q for q in shared if all(bank[q] in ("YES", "NO") for bank in banks)}

    def change(before, after, key):
        return (after[key] == "YES") - (before[key] == "YES")

    changes = {}
    for q in sorted(complete):
        whole = change(original, revision, q)
        local = {k: change(a, b, q) for k, (a, b) in chapters.items()}
        if whole or any(local.values()):
            changes[q] = {"whole": whole, "chapters": local}
    return {
        "policy": "matched_scope_verdict_changes_v1",
        "chapters": list(chapters),
        "distinct_questions": len(union),
        "missing_from_some_bank": len(union - shared),
        "shared_unassessed": len(shared - complete),
        "fully_assessed": len(complete),
        "changes": changes,
    }
