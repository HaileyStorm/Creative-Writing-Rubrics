"""Opt-in rank diagnostics for repeated readings; no data loading.

This helper does not alter historical analyzers, persisted reports, or scoring.
"""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
import math
from typing import Any

POLICY = "per_item_leave_one_repeat_out_tied_spearman_v1"
__all__ = ["POLICY", "per_item_leave_one_repeat_out", "compare_repeat_orders", "compare_repeat_methods"]


def _scalar(value: Any) -> Fraction:
    if isinstance(value, bool):
        raise ValueError("Boolean repeat scores are unsupported")
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Repeat scores must be finite")
        return Fraction.from_float(value)
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("Repeat scores must be finite")
        return Fraction(value)
    if isinstance(value, (int, Fraction)):
        return Fraction(value)
    raise ValueError("Repeat scores must be int, finite float, Decimal, or Fraction")


def _ranks(values: Sequence[Fraction]) -> list[Fraction]:
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [Fraction()] * len(values)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and values[order[end]] == values[order[start]]:
            end += 1
        rank = Fraction(start + 1 + end, 2)
        for position in range(start, end):
            ranks[order[position]] = rank
        start = end
    return ranks


def _correlation(left: Sequence[Fraction], right: Sequence[Fraction]) -> dict[str, Any]:
    n = len(left)
    if n != len(right):
        raise ValueError("Correlation item axes differ")
    x, y = _ranks(left), _ranks(right)
    mx, my = sum(x) / n, sum(y) / n
    x, y = [v - mx for v in x], [v - my for v in y]
    vx, vy = sum(v * v for v in x), sum(v * v for v in y)
    if vx == 0 and vy == 0:
        reason = "both_vectors_constant"
    elif vx == 0:
        reason = "held_out_repeat_constant"
    elif vy == 0:
        reason = "other_repeat_means_constant"
    else:
        reason = None
    result = {
        "defined": reason is None,
        "undefined_reason": reason,
        "held_out_distinct_scores": len(set(left)),
        "other_repeat_mean_distinct_scores": len(set(right)),
        "rho": None,
        "rho_sign": None,
        "rho_squared_exact": None,
    }
    if reason is None:
        covariance = sum(a * b for a, b in zip(x, y))
        squared = covariance * covariance / (vx * vy)
        result.update(
            rho=float(covariance) / math.sqrt(float(vx * vy)),
            rho_sign=(covariance > 0) - (covariance < 0),
            rho_squared_exact={"numerator": squared.numerator, "denominator": squared.denominator},
        )
    return result


def per_item_leave_one_repeat_out(values: Sequence[Sequence[Any]]) -> dict[str, Any]:
    """Correlate each repeat with the other-repeat mean of the same items.

    Rows are items and columns are repeats. Require at least two items and
    two repeats, a complete rectangular matrix, and finite numeric scalars.
    No rows are dropped, missing scores imputed, or inputs mutated.

    Decimal/Fraction/int values retain their exact values. A finite float is
    treated as its exact binary value. Means, ties, ranks and rank covariance
    use Fraction arithmetic; rho's final square root is a float approximation.
    Undefined constant-vector correlations remain null with an explicit reason.
    """
    if not isinstance(values, Sequence) or isinstance(values, (str, bytes, bytearray)) or len(values) < 2:
        raise ValueError("At least two item rows are required")
    rows = []
    repeats = None
    for row in values:
        if not isinstance(row, Sequence) or isinstance(row, (str, bytes, bytearray)):
            raise ValueError("Each item must be a repeat-score sequence")
        if repeats is None:
            repeats = len(row)
            if repeats < 2:
                raise ValueError("At least two repeats are required")
        elif len(row) != repeats:
            raise ValueError("Repeat-score matrix must be rectangular")
        rows.append(tuple(_scalar(value) for value in row))
    assert repeats is not None
    correlations = []
    for omitted in range(repeats):
        held_out = [row[omitted] for row in rows]
        other = [(sum(row, Fraction()) - row[omitted]) / (repeats - 1) for row in rows]
        correlations.append({
            "omitted_repeat_index_1based": omitted + 1,
            "compared_items": len(rows),
            "other_repeats_per_item": repeats - 1,
            **_correlation(held_out, other),
        })
    return {
        "policy": POLICY,
        "items": len(rows),
        "repetitions": repeats,
        "defined_correlations": sum(row["defined"] for row in correlations),
        "undefined_correlations": sum(not row["defined"] for row in correlations),
        "correlations": correlations,
    }


def compare_repeat_orders(
    first: Mapping[str, Any], repeat: Mapping[str, Any], reference: Mapping[str, Any],
    *, score_bounds: tuple[Any, Any], cross_readings: bool = False, shared_readers: bool = False,
    missing_bounds: bool = False,
) -> dict[str, Any]:
    """Compare two higher-is-better readings within one comparable item set.

    Use the same item IDs in all three mappings and None for unavailable
    observations. Set cross_readings to check all four choices of one score
    per item. With shared_readers, each reference maps reader IDs to scores;
    only readers of both items determine the pair's direction. All pairs have
    equal weight. No individual data is returned.
    """
    rows, missing, lo, hi, partial = _prepare(first, repeat, reference, score_bounds, shared_readers,
                                              missing_bounds)
    return _report(rows, missing, lo, hi, None, cross_readings=cross_readings,
                   shared_readers=shared_readers, partial=partial)


def _reference(value, shared_readers):
    if not shared_readers:
        return None if value is None else _scalar(value)
    if value is None:
        return {}
    if not isinstance(value, Mapping) or not all(isinstance(k, str) and k.strip() for k in value):
        raise ValueError("Expected a mapping from nonblank reader IDs to scores")
    return {k: _scalar(v) for k, v in value.items() if v is not None}


def _prepare(first, repeat, reference, score_bounds, shared_readers, missing_bounds):
    if type(missing_bounds) is not bool:
        raise ValueError("missing_bounds must be a boolean")
    partial = {} if missing_bounds else None
    if type(shared_readers) is not bool:
        raise ValueError("shared_readers must be a boolean")
    if not all(isinstance(m, Mapping) for m in (first, repeat, reference)):
        raise ValueError("Expected three item-to-score mappings")
    if len(first) < 2 or not all(isinstance(k, str) and k.strip() for k in first):
        raise ValueError("Expected at least two nonblank item IDs")
    if first.keys() != repeat.keys() or first.keys() != reference.keys():
        raise ValueError("Item IDs differ; use None for missing observations")
    if not isinstance(score_bounds, tuple) or len(score_bounds) != 2:
        raise ValueError("Expected (minimum, maximum) score bounds")
    lo, hi = map(_scalar, score_bounds)
    if lo >= hi:
        raise ValueError("Score bounds must increase")

    rows = {}
    missing = {"first_only": 0, "repeat_only": 0, "both": 0}
    for key in first:
        a, b = (None if m[key] is None else _scalar(m[key]) for m in (first, repeat))
        h = _reference(reference[key], shared_readers)
        if any(x is not None and not lo <= x <= hi for x in (a, b)):
            raise ValueError("Score outside declared bounds")
        if a is None or b is None:
            if partial is not None:
                partial[key] = (a, b, h)
            missing_pass = "first_only" if a is None else "repeat_only"
            missing["both" if a is None and b is None else missing_pass] += 1
        else:
            rows[key] = (a, b, h)
    return rows, missing, lo, hi, partial


def _rank_state(u, v):
    if u == v:
        return "stable_strict" if u else "tied_twice"
    if u and v:
        return "reversed"
    return "became_tied" if u else "tie_broken"


def _outcome(state, order, sign):
    if state == "stable_strict":
        return "right_twice" if order == sign else "wrong_twice"
    return state


def _cross_state(a, b, x, y):
    # Extremes of all four possible differences, including mixed readings.
    low, high = min(a, b) - max(x, y), max(a, b) - min(x, y)
    if low > 0 or high < 0:
        return "separated"
    if low < 0 < high:
        return "can_reverse"
    return "always_tied" if low == high else "can_tie"


def _shared(h, z):
    readers = h.keys() & z.keys()
    if not readers:
        return None, None, 0
    return sum(h[r] for r in readers), sum(z[r] for r in readers), len(readers)


def _bounds(items, partial, groups, lo, hi, shared_readers, strict, observed):
    """Outer limits: different pairs may require incompatible completions."""
    extra = possible_right = possible_wrong = 0
    pools = defaultdict(list)
    for key, row in items.items():
        pools[groups[key] if groups is not None else None].append(row)
    for key, row in partial.items():
        pool = pools[groups[key] if groups is not None else None]
        for peer in pool:
            h, z = row[2], peer[2]
            if shared_readers:
                h, z, _ = _shared(h, z)
            if h is None or z is None or h == z:
                continue
            extra += 1
            better, worse = (row, peer) if h > z else (peer, row)

            def can_win(a, b):
                return all((hi if x is None else x) > (lo if y is None else y)
                           for x, y in zip(a[:2], b[:2]))

            possible_right += can_win(better, worse)
            possible_wrong += can_win(worse, better)
        pool.append(row)
    total = strict + extra
    return {
        "strict_reference_pairs": total, "incomplete_pairs": extra,
        "net_stable_low": (observed - possible_wrong) / total if total else None,
        "net_stable_high": (observed + possible_right) / total if total else None,
    }


def _report(items, missing, lo, hi, groups, baseline_rows=None, *, cross_readings=False,
            shared_readers=False, partial=None):
    rows = items.values()
    pools = defaultdict(list)
    for key in items:
        pools[groups[key] if groups is not None else None].append(key)

    def direction(x, y):
        return (x > y) - (x < y)

    ranks = dict(stable_strict=0, reversed=0, tied_twice=0, became_tied=0, tie_broken=0)
    outcomes = dict(right_twice=0, wrong_twice=0, reversed=0, tied_twice=0,
                    became_tied=0, tie_broken=0)
    transitions = ({k: dict.fromkeys(outcomes, 0) for k in outcomes}
                   if baseline_rows is not None else None)
    if cross_readings:
        columns = ("separated", "can_tie", "can_reverse", "always_tied")
        mixed = {k: dict.fromkeys(columns, 0) for k in ("all_pairs", *outcomes)}
    missing_ref = tied_ref = first_points = repeat_points = 0
    overlap = defaultdict(int)
    pairs = (pair for pool in pools.values() for pair in combinations(pool, 2))
    for left, right in pairs:
        a, b, h = items[left]
        x, y, z = items[right]
        u, v = direction(a, x), direction(b, y)
        state = _rank_state(u, v)
        ranks[state] += 1
        if cross_readings:
            cross = _cross_state(a, b, x, y)
            mixed["all_pairs"][cross] += 1
        if shared_readers:
            h, z, count = _shared(h, z)
            overlap[count] += 1
        if h is None or z is None:
            missing_ref += 1
        elif h == z:
            tied_ref += 1
        else:
            sign = direction(h, z)
            first_points += 1 + u*sign
            repeat_points += 1 + v*sign
            state = _outcome(state, u, sign)
            outcomes[state] += 1
            if cross_readings:
                mixed[state][cross] += 1
            if baseline_rows is not None:
                p, q, _ = baseline_rows[left]
                r, s, _ = baseline_rows[right]
                first, second = direction(p, r), direction(q, s)
                prior = _outcome(_rank_state(first, second), first, sign)
                transitions[prior][state] += 1

    n, strict = len(rows), sum(outcomes.values())
    drift = sum((abs(a - b) for a, b, _ in rows), Fraction())
    return {
        "policy": "matched_repeat_orders_v1",
        **({"missing_bounds": _bounds(items, partial, groups, lo, hi, shared_readers, strict,
                                      outcomes["right_twice"] - outcomes["wrong_twice"])}
           if partial is not None else {}),
        **({"shared_reader_pairs_by_count": dict(sorted(overlap.items()))} if shared_readers else {}),
        "planned_items": n + sum(missing.values()), "matched_items": n, "missing_scores": missing,
        "floor": [sum(row[i] == lo for row in rows) for i in (0, 1)],
        "ceiling": [sum(row[i] == hi for row in rows) for i in (0, 1)],
        "mean_absolute_drift_pct_points": float(100 * drift / (n * (hi - lo))) if n else None,
        "rank_trials": sum(ranks.values()), "ranks": ranks,
        "missing_reference_pairs": missing_ref, "tied_reference_pairs": tied_ref,
        "strict_reference_pairs": strict, "outcomes": outcomes,
        "first_credit": first_points / (2 * strict) if strict else None,
        "repeat_credit": repeat_points / (2 * strict) if strict else None,
        "net_stable": (outcomes["right_twice"] - outcomes["wrong_twice"]) / strict if strict else None,
        **({"transitions_from_baseline": transitions} if transitions is not None else {}),
        **({"cross_readings": mixed} if cross_readings else {}),
    }


def compare_repeat_methods(
    first: Mapping[str, Mapping[str, Any]], repeat: Mapping[str, Mapping[str, Any]],
    reference: Mapping[str, Any], *, score_bounds: Mapping[str, tuple[Any, Any]],
    groups: Mapping[str, str] | None = None,
    baseline: str | None = None,
    cross_readings: bool = False,
    shared_readers: bool = False,
    missing_bounds: bool = False,
) -> dict[str, Any]:
    """Report available and common two-pass results, comparing only within groups.

    First and repeat map method names to item scores. Explicit None denotes
    missing data. Report one count per eligible unordered pair, not per group.
    A named baseline adds common-pair outcome tables for the other methods.
    Set cross_readings to check mixed scores in both available and common sets.
    Set shared_readers for item-to-reader score maps as in compare_repeat_orders.
    """
    if (not all(isinstance(m, Mapping) for m in (first, repeat, reference, score_bounds))
            or len(first) < 2 or not all(isinstance(k, str) and k.strip() for k in first)
            or first.keys() != repeat.keys() or first.keys() != score_bounds.keys()):
        raise ValueError("Expected matching readings and bounds for at least two named methods")
    if groups is not None and (not isinstance(groups, Mapping) or groups.keys() != reference.keys()
                               or not all(isinstance(g, str) and g.strip() for g in groups.values())):
        raise ValueError("Expected a nonblank group for every item")
    if baseline is not None and (not isinstance(baseline, str) or baseline not in first):
        raise ValueError("Expected a named baseline method")
    prepared = {k: _prepare(first[k], repeat[k], reference, score_bounds[k], shared_readers, missing_bounds)
                for k in first}
    common = set(reference)
    for rows, *_ in prepared.values():
        common.intersection_update(rows)
    results = {}
    for name, (rows, missing, lo, hi, partial) in prepared.items():
        selected = {k: row for k, row in rows.items() if k in common}
        results[name] = {
            "available": _report(rows, missing, lo, hi, groups, cross_readings=cross_readings,
                                 shared_readers=shared_readers, partial=partial),
            "common": _report(selected, dict.fromkeys(missing, 0), lo, hi, groups,
                              prepared[baseline][0] if baseline is not None and name != baseline else None,
                              cross_readings=cross_readings, shared_readers=shared_readers),
        }
    return {"policy": "matched_repeat_methods_v1", "planned_items": len(reference),
            "common_items": len(common), "within_groups": groups is not None, "methods": results,
            **({"baseline": baseline} if baseline is not None else {})}
