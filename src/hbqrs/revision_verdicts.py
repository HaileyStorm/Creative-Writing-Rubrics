"""Describe repeated before/after verdicts without recomputing a score."""
from collections.abc import Mapping

from .core import HBQError, VERDICTS


def compare_revision_verdicts(
    original: Mapping[str, str | None],
    revision: Mapping[str, str | None],
    *,
    original_repeat: Mapping[str, str | None],
    revision_repeat: Mapping[str, str | None],
) -> dict:
    """Compare two readings of each version using the same planned checks.

    Supply explicit None for a missing verdict. Keys must identify the same
    question and scope across versions. The caller verifies correspondence,
    run independence, evidence and provenance.
    """
    banks = original, revision, original_repeat, revision_repeat
    for bank in banks:
        if (not isinstance(bank, Mapping) or not bank or bank.keys() != original.keys()
                or any(not isinstance(k, str) or not k.strip() for k in bank)):
            raise HBQError("Supply the same nonempty check roster with nonblank string IDs")
        if any(v is not None and (not isinstance(v, str) or v not in VERDICTS)
               for v in bank.values()):
            raise HBQError("Expected a verdict or None for each check")

    stable = {("NO", "YES"): "repaired", ("YES", "NO"): "new_failure",
              ("NO", "NO"): "still_fails", ("YES", "YES"): "still_passes"}
    groups = {name: [] for name in (*stable.values(), "disputed", "unassessed", "missing")}
    for key in sorted(original):
        a,b,c,d = values = [bank[key] for bank in banks]
        if None in values:
            status = "missing"
        elif any(v not in ("YES", "NO") for v in values):
            status = "unassessed"
        elif (a,b) != (c,d):
            status = "disputed"
        else:
            status = stable[a,b]
        groups[status].append(key)
    return {"policy": "repeated_revision_verdicts_v1", "planned": len(original), **groups}
