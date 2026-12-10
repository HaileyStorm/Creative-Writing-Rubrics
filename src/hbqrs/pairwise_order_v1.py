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
