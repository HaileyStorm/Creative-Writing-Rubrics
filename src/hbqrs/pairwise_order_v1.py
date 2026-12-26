"""Opt-in reconciliation of two independently recorded pairwise orders."""
from __future__ import annotations

from collections import Counter
from collections.abc import Mapping

POLICY = "pairwise_order_dispositions_v1"
_CHOICES = frozenset(("A", "B", "TIE", "CANNOT_ASSESS"))


def reconcile_pairwise_orders(forward: str | None, reverse: str | None) -> dict:
    """Reconcile A/B and B/A presentations in the original A/B frame.

    Each input is the displayed-side choice for its presentation; None means
    the order is unavailable. Both inputs are retained in the result. A tie
    requires two ties; any other fully assessed disagreement is discordant.
    This helper does not validate response provenance or judge accuracy.
    """
    for value in (forward, reverse):
        if value is not None and (type(value) is not str or value not in _CHOICES):
            raise ValueError("Each order must be A, B, TIE, CANNOT_ASSESS, or None")
    if forward is None and reverse is None:
        status = "MISSING_BOTH"
    elif forward is None or reverse is None:
        status = "MISSING_ONE"
    elif forward == reverse == "CANNOT_ASSESS":
        status = "CA_BOTH"
    elif "CANNOT_ASSESS" in (forward, reverse):
        status = "CA_MIXED"
    elif forward == reverse == "TIE":
        status = "TIE"
    elif (forward, reverse) == ("A", "B"):
        status = "ORIGINAL_A"
    elif (forward, reverse) == ("B", "A"):
        status = "ORIGINAL_B"
    else:
        status = "ORDER_DISCORDANT"
    return {"policy": POLICY, "forward": forward, "reverse": reverse, "status": status}


def _transition(first: str | None, second: str | None) -> str:
    if first in (None, "CANNOT_ASSESS") or second in (None, "CANNOT_ASSESS"):
        return "missing"
    if first == second:
        return "tied_twice" if first == "TIE" else "same_strict"
    return "tie_change" if "TIE" in (first, second) else "reversal"


def reconcile_repeated_orders(
    forward: str | None, reverse: str | None, *,
    forward_repeat: str | None, reverse_repeat: str | None,
) -> dict:
    """Compare two complete schedules, retaining missing and abstaining slots.

    Supply displayed choices, not decoded winners. A single unresolved slot
    prevents a preference. This summarizes decisions, not judge independence.
    """
    passes = [reconcile_pairwise_orders(forward, reverse),
              reconcile_pairwise_orders(forward_repeat, reverse_repeat)]
    repeats = {"forward": _transition(forward, forward_repeat),
               "reverse": _transition(reverse, reverse_repeat)}
    swaps = []
    for row in passes:
        left, right = row["forward"], row["reverse"]
        decoded = {"A": "B", "B": "A"}.get(right, right)
        change = _transition(left, decoded)
        if change == "reversal":
            change = "both_first" if left == "A" else "both_second"
        swaps.append(change)
    if "missing" in swaps:
        status = "INCOMPLETE"
    elif passes[0]["status"] == passes[1]["status"] != "ORDER_DISCORDANT":
        status = passes[0]["status"]
    else:
        status = "MIXED"
    return {"policy": "pairwise_repeated_orders_v1", "status": status,
            "passes": passes, "fixed_order": repeats, "swapped_order": swaps}


def _assessment_changes(readings):
    """Compare the same edit twice in place and twice across positions."""
    result = {}
    for arm, slots in readings.items():
        # Orient swaps first-position to second-position for either edit.
        swaps = ((0, 1), (2, 3)) if arm == "ORIGINAL_A" else ((1, 0), (3, 2))
        result[arm] = {}
        for field in ("change", "voice", "defect"):
            values = [item[field] if item is not None else None for item in slots]

            def transition(i, j):
                a, b = values[i], values[j]
                if a is None or b is None:
                    return "unavailable"
                if "unclear" in (a, b):
                    return "unclear"
                return "same" if a == b else f"{a}_to_{b}"

            result[arm][field] = {
                "fixed_order": [transition(0, 2), transition(1, 3)],
                "swapped_order": [transition(i, j) for i, j in swaps],
            }
    return result


def reconcile_revision_orders(
    forward: Mapping | None, reverse: Mapping | None, *,
    forward_repeat: Mapping | None, reverse_repeat: Mapping | None,
    explain_changes: bool = False,
) -> dict:
    """Separate a preference between edits from improvement over the unedited draft.

    A and B in each input are displayed positions, including on the reverse pass.
    Each position has an independent assessment against the unedited draft.
    Missing or ungrounded assessments cannot support a preference.
    Set explain_changes to compare each edit's assessments across orders and repeats.
    """
    choices = []
    evidence = {"ORIGINAL_A": Counter(), "ORIGINAL_B": Counter()}
    slots = {arm: [None]*4 for arm in evidence}
    for index, reading in enumerate((forward, reverse, forward_repeat, reverse_repeat)):
        if reading is None:
            choices.append(None)
            for counts in evidence.values():
                counts["missing"] += 1
            continue
        if not isinstance(reading, Mapping) or not {"choice", "A", "B"} <= reading.keys():
            raise ValueError("Expected a choice and two displayed revision assessments")
        choice = reading["choice"]
        if type(choice) is not str or choice not in _CHOICES:
            raise ValueError("Invalid displayed revision choice")
        displayed = ("A", "B") if index % 2 == 0 else ("B", "A")
        for original, side in zip(("ORIGINAL_A", "ORIGINAL_B"), displayed):
            counts = evidence[original]
            item = reading[side]
            if not isinstance(item, Mapping) or type(item.get("grounded")) is not bool:
                raise ValueError("Expected a grounded flag for each revision")
            if not item["grounded"]:
                counts["unsupported"] += 1
                choice = None
                continue
            change, voice, defect = (item.get(k) for k in ("change", "voice", "defect"))
            if (change not in ("better", "level", "worse", "unclear")
                    or voice not in ("kept", "lost", "unclear")
                    or defect not in ("yes", "no", "unclear")):
                raise ValueError("Invalid assessment against the unedited draft")
            counts["change_" + change] += 1
            counts["voice_" + voice] += 1
            counts["defect_" + defect] += 1
            slots[original][index] = item
            if (change, voice, defect) == ("better", "kept", "no"):
                counts["improved"] += 1
        choices.append(choice)
    preference = reconcile_repeated_orders(
        choices[0], choices[1], forward_repeat=choices[2], reverse_repeat=choices[3])
    improving = [arm for arm, counts in evidence.items() if counts["improved"] == 4]
    return {"policy": "revision_orders_v1", "preference": preference,
            "against_draft": {k: dict(v) for k, v in evidence.items()},
            "consistent_improvements": improving,
            **({"assessment_changes": _assessment_changes(slots)} if explain_changes else {})}
