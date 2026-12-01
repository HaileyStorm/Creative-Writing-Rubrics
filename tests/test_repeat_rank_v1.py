"""Invented repeat matrices only; no research inputs or reference labels."""
from copy import deepcopy
from decimal import Decimal
from fractions import Fraction
import math

import pytest

from hbqrs.repeat_rank_v1 import POLICY, per_item_leave_one_repeat_out


def test_six_item_witness_preserves_item_axis_and_input():
    values = [[i] * 5 for i in range(6)]
    before = deepcopy(values)
    result = per_item_leave_one_repeat_out(values)
    # The historical zip-transpose produces four numbers, not six item means.
    historical_other = list(zip(*(row[1:] for row in values)))
    assert len(historical_other) == 4
    assert result["policy"] == POLICY
    assert result["defined_correlations"] == 5
    assert [row["rho"] for row in result["correlations"]] == [1.0] * 5
    assert all(row["compared_items"] == 6 and row["other_repeats_per_item"] == 4 for row in result["correlations"])
    assert values == before


def test_four_item_witness_catches_silent_axis_alignment_error():
    offsets = [0, 4, 1, 3, 2]
    values = [[base + offset for offset in offsets] for base in (0, 10, 20, 30)]
    result = per_item_leave_one_repeat_out(values)
    assert result["items"] == 4
    assert [row["rho"] for row in result["correlations"]] == [1.0] * 5
    assert all(row["rho_squared_exact"] == {"numerator": 1, "denominator": 1} for row in result["correlations"])


def test_ties_constant_nulls_and_exact_numeric_inputs():
    values = [[1, 1, 1, 1, 1], [1, 2, 2, 2, 2], [3, 3, 3, 3, 3]]
    first = per_item_leave_one_repeat_out(values)["correlations"][0]
    assert first["rho"] == pytest.approx(math.sqrt(3) / 2)
    assert first["rho_squared_exact"] == {"numerator": 3, "denominator": 4}
    assert first["rho_sign"] == 1
    constant = per_item_leave_one_repeat_out([[Decimal("1.1")] * 5, [Fraction(11, 10)] * 5])
    assert constant["defined_correlations"] == 0 and constant["undefined_correlations"] == 5
    assert all(row["rho"] is None and row["undefined_reason"] == "both_vectors_constant" for row in constant["correlations"])
    one_axis_constant = per_item_leave_one_repeat_out([[1, 1, 1], [2, 1, 1]])["correlations"]
    assert one_axis_constant[0]["undefined_reason"] == "other_repeat_means_constant"
    assert one_axis_constant[1]["undefined_reason"] == "held_out_repeat_constant"
    # Two repeats work without a five-repeat-specific assumption; finite floats
    # are accepted as exact binary input values, rather than rounded decimals.
    pair = per_item_leave_one_repeat_out([[.1, .1], [.2, .2]])
    assert [row["rho"] for row in pair["correlations"]] == [1.0, 1.0]


def test_invalid_matrices_fail_without_omission_or_imputation():
    invalid = [[], [[1, 2]], [[1], [2]], [[1, 2], [3]], "12", ["12", "34"],
               [[True, 1], [2, 2]], [[float("nan"), 1], [2, 2]],
               [[float("inf"), 1], [2, 2]], [[Decimal("Infinity"), 1], [2, 2]],
               [["1", 1], [2, 2]], [[None, 1], [2, 2]]]
    for value in invalid:
        with pytest.raises(ValueError):
            per_item_leave_one_repeat_out(value)
