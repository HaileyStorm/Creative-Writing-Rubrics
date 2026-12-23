"""Offline scoring of supplied observations. Does not authenticate execution."""
from collections import Counter
from itertools import combinations, product
import json

from prepare import canonical, digest, inventory

SLOTS = "5198f5446000663d2991806ba3ff514ff5961175e7f2cc1829ffd25c8a3ebd9e"
ARMS = ("static", "offline", "brief", "visible")
VERSIONS = ("original", "generic", "cwr")
PAIRS = tuple(combinations(range(3), 2))


def unique(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("Repeated response key")
    return result


def level(raw, draft):
    response = json.loads(raw, object_pairs_hook=unique)
    if type(response) is not dict or set(response) != {"level", "quote", "reason"}:
        raise ValueError("Unexpected response fields")
    value, quote, reason = (response[k] for k in ("level", "quote", "reason"))
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Missing reason")
    if type(value) is int and 0 <= value <= 3:
        if not isinstance(quote, str) or not quote.strip() or quote not in draft:
            raise ValueError("Ungrounded draft quote")
    elif value not in ("NOT_APPLICABLE", "CANNOT_ASSESS") or quote is not None:
        raise ValueError("Invalid rating or abstention")
    return value


def order(values, i, j):
    a, b, c, d = values[i], values[j], values[i+3], values[j+3]
    if not all(type(v) is int for v in (a, b, c, d)):
        return "unavailable"
    if a == b:
        return "persistent_tie" if c == d else "tie_broken"
    if c == d:
        return "became_tied"
    return "stable_strict" if (a-b)*(c-d) > 0 else "reversed"


def describe(values):
    numeric = [v for v in values if type(v) is int]
    drift = [abs(a-b) for a, b in zip(values[:3], values[3:]) if type(a) is int and type(b) is int]
    ranks = [order(values, i, j) for i, j in PAIRS]
    winners = {}
    for i, j in PAIRS:
        pair = VERSIONS[i]+"/"+VERSIONS[j]
        winners[pair] = []
        for offset in (0, 3):
            a, b = values[i+offset], values[j+offset]
            if type(a) is not int or type(b) is not int:
                winners[pair].append("unavailable")
            else:
                winners[pair].append("tie" if a == b else VERSIONS[i if a > b else j])
    # Missing positions share a draft across pairs. Enumerate jointly, not pair by pair.
    possibilities = product(*[(v,) if type(v) is int else range(4) for v in values])
    counts = {sum(order(row, i, j) == "stable_strict" for i, j in PAIRS) for row in possibilities}
    return dict(scored=len(numeric), floor=numeric.count(0), ceiling=numeric.count(3),
                unscored=Counter(v for v in values if type(v) is not int),
                drift_pairs=len(drift), absolute_drift_sum=sum(drift),
                ranks=ranks, winners=winners, stable_count_bounds=[min(counts), max(counts)])


def compare(control, variant):
    pairs = [(a, b) for a, b in zip(control["ranks"], variant["ranks"], strict=True)
             if "unavailable" not in (a, b)]
    lo, hi = control["stable_count_bounds"]
    v_lo, v_hi = variant["stable_count_bounds"]
    return dict(shared=len(pairs), transitions=Counter(a+"->"+b for a, b in pairs),
                shared_stable_delta=sum((b == "stable_strict")-(a == "stable_strict") for a, b in pairs),
                all_three_stable_delta_bounds=[v_lo-hi, v_hi-lo])


def analyze(records):
    """Rows: (slot tuple, prompt hash, observation ID, settings hash, response JSON or None)."""
    slots, sources, _ = inventory()
    if digest(canonical([list(k)+[v] for k, v in sorted(slots.items())])) != SLOTS:
        raise ValueError("Prompt inventory differs")
    values, identities, conditions, commitments = {}, set(), set(), []
    for key, prompt, identity, settings, raw in records:
        if (type(key) is not tuple or len(key) != 4 or type(key[-1]) is not int
                or key not in slots or slots[key] != prompt or key in values):
            raise ValueError("Unknown, duplicate or mismatched position")
        if not isinstance(identity, str) or not identity.strip() or identity in identities:
            raise ValueError("Missing or reused observation ID")
        identities.add(identity)
        if (not isinstance(settings, str) or len(settings) != 64
                or set(settings) - set("0123456789abcdef")):
            raise ValueError("Invalid settings commitment")
        conditions.add(settings)
        if len(conditions) > 1:
            raise ValueError("Different judge conditions")
        root, _, version, _ = key
        if raw is None:
            values[key] = "NO_RESPONSE"
        elif not isinstance(raw, str):
            raise ValueError("Supply original response JSON text")
        else:
            try:
                values[key] = level(raw, sources[root][1][version])
            except ValueError:
                values[key] = "INVALID_RESPONSE"
        commitments.append([key, prompt, digest(identity), settings, None if raw is None else digest(raw)])
    results = {}
    for root, (form, _) in sources.items():
        arms = {arm: describe([values.get((root, arm, v, cycle), "MISSING")
                               for cycle in (1, 2) for v in VERSIONS]) for arm in ARMS}
        results[root] = dict(form=form, generic_exception=form == "excerpt", arms=arms,
                             versus_static={k: compare(arms["static"], arms[k]) for k in ARMS[1:]})
    return dict(planned=len(slots), supplied=len(values), settings=next(iter(conditions), None),
                slot_digest=SLOTS, observations_sha256=digest(canonical(sorted(commitments))),
                roots=results, native_execution_verified=False)
