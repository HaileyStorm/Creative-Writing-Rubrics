"""Opt-in two-item grouped paired-reference diagnostics; no data loading."""
from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from decimal import Decimal
from fractions import Fraction
import math
from typing import Any

POLICY = "grouped_two_item_paired_reference_v1"
__all__ = ["POLICY", "compare_grouped_reference"]


def _scalar(value: Any) -> Fraction:
    # Match repeat_rank_v1: floats retain their exact binary values.
    if isinstance(value, bool):
        raise ValueError("Boolean scalars are unsupported")
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Scalars must be finite")
        return Fraction.from_float(value)
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("Scalars must be finite")
        return Fraction(value)
    if isinstance(value, (int, Fraction)):
        return Fraction(value)
    raise ValueError("Scalars must be int, finite float, Decimal, or Fraction")


def _sequence(value: Any) -> bool:
    return isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray))


def _rational(value: Fraction) -> dict[str, int]:
    return {"numerator": value.numerator, "denominator": value.denominator}


def _distribution(values: list[Fraction], bounds: tuple[Fraction, Fraction] | None) -> dict[str, Any]:
    counts = Counter(values)
    return {"n": len(values), "distinct_levels": len(counts), "largest_equal_value_block": max(counts.values()),
            "equal_unordered_pairs": sum(n * (n - 1) // 2 for n in counts.values()),
            "unordered_pair_denominator": len(values) * (len(values) - 1) // 2,
            "at_lower_bound": None if bounds is None else counts[bounds[0]],
            "at_upper_bound": None if bounds is None else counts[bounds[1]]}


def _pair_order(groups: Mapping[str, list[dict[str, Any]]], dimension: str,
                baseline: str, candidate: str) -> dict[str, Any]:
    labels = ("agree", "reverse", "score_tie")
    tied_labels = ("score_tie", "tie_broken")
    strict = {a: {b: 0 for b in labels} for a in labels}
    tied = {a: {b: 0 for b in tied_labels} for a in tied_labels}
    counts = {arm: {"agree": 0, "reverse": 0, "score_tie_on_reference_strict": 0,
                    "score_tie_on_reference_tied": 0, "tie_broken_on_reference_tied": 0}
              for arm in (baseline, candidate)}
    reference_strict = 0
    for rows in groups.values():
        first, second = sorted(rows, key=lambda row: row["id"])
        delta = second["reference"][dimension] - first["reference"][dimension]
        direction = (delta > 0) - (delta < 0)
        reference_strict += bool(direction)
        observed = []
        for arm in (baseline, candidate):
            difference = second["scores"][arm][dimension] - first["scores"][arm][dimension]
            model_direction = (difference > 0) - (difference < 0)
            if direction:
                label = "score_tie" if not model_direction else "agree" if model_direction == direction else "reverse"
                counts[arm]["score_tie_on_reference_strict" if label == "score_tie" else label] += 1
            else:
                label = "score_tie" if not model_direction else "tie_broken"
                counts[arm][label + "_on_reference_tied"] += 1
            observed.append(label)
        (strict if direction else tied)[observed[0]][observed[1]] += 1
    return {"group_denominator": len(groups), "reference_strict_pairs": reference_strict,
            "reference_tied_pairs": len(groups) - reference_strict, "arms": counts,
            "paired_reference_strict_3x3": strict, "paired_reference_tied_2x2": tied,
            "matrix_rows": baseline, "matrix_columns": candidate}


def compare_grouped_reference(rows: Sequence[Mapping[str, Any]], *, dimensions: Sequence[str],
                              baseline: str, candidate: str,
                              score_bounds: Sequence[Any] | None = None) -> dict[str, Any]:
    """Compare two complete scoring arms against common grouped references.

    Every row has exactly id, group, reference and scores. Reference maps every
    dimension to a scalar; scores maps the two named arms to the same dimensions.
    IDs are unique; each group has exactly two items. All dimensions, items and
    groups receive equal weight at their respective MAE aggregation stages.

    Missing/Boolean/nonfinite scalars or incomplete groups/arms are rejected;
    no rows are dropped or inputs mutated. int/Decimal/Fraction stay exact;
    finite floats are exact binary values, matching repeat_rank_v1. Bounds are
    optional common inclusive model-score bounds, never reference restrictions.
    Provenance, eligibility, scale/orientation and admission are caller duties.
    """
    if not _sequence(rows) or not rows or not _sequence(dimensions) or not dimensions:
        raise ValueError("Nonempty row and dimension sequences are required")
    if any(not isinstance(d, str) or not d for d in dimensions) or len(set(dimensions)) != len(dimensions):
        raise ValueError("Dimensions must be unique nonempty strings")
    if any(not isinstance(a, str) or not a for a in (baseline, candidate)) or baseline == candidate:
        raise ValueError("Two distinct nonempty arm names are required")
    dims = tuple(dimensions); arms = (baseline, candidate); bounds = None
    if score_bounds is not None:
        if not _sequence(score_bounds) or len(score_bounds) != 2:
            raise ValueError("Score bounds must contain two scalars")
        bounds = (_scalar(score_bounds[0]), _scalar(score_bounds[1]))
        if bounds[0] >= bounds[1]:
            raise ValueError("Score bounds must increase")
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    ids = set()
    for row in rows:
        if not isinstance(row, Mapping) or set(row) != {"id", "group", "reference", "scores"}:
            raise ValueError("Rows must contain exactly id, group, reference and scores")
        if any(not isinstance(row[k], str) or not row[k] for k in ("id", "group")) or row["id"] in ids:
            raise ValueError("Unique nonempty item IDs and nonempty groups are required")
        if not isinstance(row["reference"], Mapping) or set(row["reference"]) != set(dims):
            raise ValueError("Complete reference dimensions are required")
        if not isinstance(row["scores"], Mapping) or set(row["scores"]) != set(arms):
            raise ValueError("Both complete scoring arms are required")
        normalized = {"id": row["id"], "reference": {d: _scalar(row["reference"][d]) for d in dims}, "scores": {}}
        for arm in arms:
            scores = row["scores"][arm]
            if not isinstance(scores, Mapping) or set(scores) != set(dims):
                raise ValueError("Complete score dimensions are required")
            normalized["scores"][arm] = {d: _scalar(scores[d]) for d in dims}
            if bounds is not None and any(not bounds[0] <= v <= bounds[1] for v in normalized["scores"][arm].values()):
                raise ValueError("Model score outside declared bounds")
        ids.add(row["id"]); groups[row["group"]].append(normalized)
    if any(len(items) != 2 for items in groups.values()):
        raise ValueError("Exactly two items per group are required")
    errors = {arm: [] for arm in arms}
    for items in groups.values():
        for arm in arms:
            errors[arm].append(sum((sum((abs(row["scores"][arm][d] - row["reference"][d]) for d in dims), Fraction())
                                           / len(dims) for row in items), Fraction()) / 2)
    means = {arm: sum(values, Fraction()) / len(groups) for arm, values in errors.items()}
    differences = [new - old for old, new in zip(errors[baseline], errors[candidate])]
    return {"policy": POLICY, "groups": len(groups), "items": len(rows), "dimensions": list(dims),
            "baseline": baseline, "candidate": candidate,
            "equal_group_mae": {arm: _rational(value) for arm, value in means.items()},
            "candidate_minus_baseline_mae": _rational(means[candidate] - means[baseline]),
            "candidate_group_wins_ties_losses": {"wins": sum(d < 0 for d in differences), "ties": sum(d == 0 for d in differences),
                                                 "losses": sum(d > 0 for d in differences), "denominator": len(groups)},
            "pair_order_by_dimension": {d: _pair_order(groups, d, baseline, candidate) for d in dims},
            "score_bounds": None if bounds is None else [_rational(v) for v in bounds],
            "score_distributions": {arm: {d: _distribution([row["scores"][arm][d] for items in groups.values() for row in items], bounds)
                                           for d in dims} for arm in arms}}
