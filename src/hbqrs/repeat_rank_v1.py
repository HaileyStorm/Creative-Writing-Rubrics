"""Opt-in per-item leave-one-repeat-out rank diagnostic; no data loading.

This helper does not alter historical analyzers, persisted reports, or scoring.
"""
from __future__ import annotations

from collections.abc import Sequence
from decimal import Decimal
from fractions import Fraction
import math
from typing import Any

POLICY = "per_item_leave_one_repeat_out_tied_spearman_v1"
__all__ = ["POLICY", "per_item_leave_one_repeat_out"]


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
