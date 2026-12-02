"""Pure grouped numeric-reference comparison with a caller-fixed scalar control."""
from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from decimal import Decimal
from fractions import Fraction
import math
from typing import Any

POLICY = 'grouped_numeric_reference_fixed_scalar_control_v1'
__all__ = ['POLICY', 'compare_grouped_scalar_controls']


def _scalar(value: Any) -> Fraction:
    """Match CWR repeat_rank_v1: finite floats retain their exact binary value."""
    if isinstance(value, bool):
        raise ValueError('Boolean scalars are unsupported')
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError('Scalars must be finite')
        return Fraction.from_float(value)
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError('Scalars must be finite')
        return Fraction(value)
    if isinstance(value, (int, Fraction)):
        return Fraction(value)
    raise ValueError('Scalars must be int, finite float, Decimal, or Fraction')


def _sequence(value: Any) -> bool:
    return isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray))


def _labels(value: Any) -> tuple[str, ...]:
    if not _sequence(value) or not value or any(not isinstance(x, str) or not x for x in value):
        raise ValueError('Nonempty explicit label sequences are required')
    if len(set(value)) != len(value):
        raise ValueError('Labels must be unique')
    return tuple(value)


def _rational(value: Fraction) -> dict[str, int]:
    return {'numerator': value.numerator, 'denominator': value.denominator}


def compare_grouped_scalar_controls(items: Sequence[Mapping[str, Any]], *, dimensions: Sequence[str],
                                    arms: Sequence[str], fixed_scalar: Any) -> dict[str, Any]:
    """Return aggregate MAEs and each arm's paired group errors versus a constant.

    Rows contain exactly id, group, reference and scores. Every reference maps
    all explicit dimensions to finite numbers; scores maps all explicit arms to
    the same complete dimensions. IDs are unique; groups may have any positive
    size. Nothing is dropped, fitted, mapped, imputed or mutated. The caller
    must supply commensurate scales and the intended complete study membership.
    No item/group IDs or individual item values are returned.
    """
    dims, names = _labels(dimensions), _labels(arms)
    fixed = _scalar(fixed_scalar)
    if not _sequence(items) or not items:
        raise ValueError('A nonempty complete item sequence is required')
    groups: dict[str, list[tuple[dict[str, Fraction], dict[str, dict[str, Fraction]]]]] = defaultdict(list)
    seen = set()
    for row in items:
        if not isinstance(row, Mapping) or set(row) != {'id', 'group', 'reference', 'scores'}:
            raise ValueError('Items must contain exactly id, group, reference and scores')
        if any(not isinstance(row[k], str) or not row[k] for k in ('id', 'group')) or row['id'] in seen:
            raise ValueError('Unique nonempty item IDs and nonempty groups are required')
        if not isinstance(row['reference'], Mapping) or set(row['reference']) != set(dims):
            raise ValueError('Complete explicit reference dimensions are required')
        if not isinstance(row['scores'], Mapping) or set(row['scores']) != set(names):
            raise ValueError('The same complete explicit arms are required')
        reference = {d: _scalar(row['reference'][d]) for d in dims}; scores = {}
        for arm in names:
            if not isinstance(row['scores'][arm], Mapping) or set(row['scores'][arm]) != set(dims):
                raise ValueError('Complete explicit score dimensions are required')
            scores[arm] = {d: _scalar(row['scores'][arm][d]) for d in dims}
        groups[row['group']].append((reference, scores)); seen.add(row['id'])
    # Store only group-error vectors internally; source identifiers never enter output.
    control = {d: [] for d in dims}
    errors = {arm: {d: [] for d in dims} for arm in names}
    differences = {arm: [] for arm in names}
    for rows in groups.values():
        constant_group = {}; arm_group = {arm: {} for arm in names}
        for d in dims:
            constant_group[d] = sum((abs(fixed-reference[d]) for reference, _ in rows), Fraction())/len(rows)
            control[d].append(constant_group[d])
            for arm in names:
                arm_group[arm][d] = sum((abs(scores[arm][d]-reference[d]) for reference, scores in rows), Fraction())/len(rows)
                errors[arm][d].append(arm_group[arm][d])
        control_mean = sum(constant_group.values(), Fraction())/len(dims)
        for arm in names:
            differences[arm].append(sum(arm_group[arm].values(), Fraction())/len(dims)-control_mean)
    control_means = {d: sum(values, Fraction())/len(groups) for d, values in control.items()}
    control_overall = sum(control_means.values(), Fraction())/len(dims)
    results = {}
    for arm in names:
        means = {d: sum(values, Fraction())/len(groups) for d, values in errors[arm].items()}
        overall = sum(means.values(), Fraction())/len(dims); delta = differences[arm]
        results[arm] = {'mae_by_dimension': {d: _rational(v) for d, v in means.items()},
                        'equal_dimension_aggregate_mae': _rational(overall),
                        'arm_minus_control_mae_by_dimension': {d: _rational(v-control_means[d]) for d, v in means.items()},
                        'arm_minus_control_aggregate_mae': _rational(overall-control_overall),
                        'group_wins_ties_losses': {'wins': sum(v < 0 for v in delta), 'ties': sum(v == 0 for v in delta),
                                                   'losses': sum(v > 0 for v in delta), 'denominator': len(groups)}}
    return {'policy': POLICY, 'items': len(items), 'groups': len(groups), 'dimensions': list(dims), 'arms': list(names),
            'group_size_counts': {size: count for size, count in sorted(Counter(map(len, groups.values())).items())},
            'control': {'fixed_scalar': _rational(fixed), 'mae_by_dimension': {d: _rational(v) for d, v in control_means.items()},
                        'equal_dimension_aggregate_mae': _rational(control_overall)},
            'comparisons': results,
            'weighting': 'Mean item absolute errors within each group; equal groups; equal dimensions for aggregate.',
            'group_win_definition': 'Arm aggregate group MAE below control; exact equality ties. Negative arm-minus-control favors arm.',
            'item_or_group_identifiers_returned': False}
