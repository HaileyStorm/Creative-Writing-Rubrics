"""Opt-in reconciliation of two independently recorded pairwise orders."""
from __future__ import annotations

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
