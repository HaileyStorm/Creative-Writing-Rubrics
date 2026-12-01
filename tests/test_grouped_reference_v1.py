"""Invented data only; no research inputs or persisted results."""
from copy import deepcopy
from decimal import Decimal
from fractions import Fraction
import math
import pytest
from hbqrs.grouped_reference_v1 import POLICY, compare_grouped_reference


def rows():
    return [
        {"id": "a", "group": "g", "reference": {"x": 0, "y": 0}, "scores": {"old": {"x": 0, "y": 0}, "new": {"x": 0, "y": 0}}},
        {"id": "b", "group": "g", "reference": {"x": 2, "y": 2}, "scores": {"old": {"x": 0, "y": 0}, "new": {"x": 2, "y": 2}}},
        {"id": "c", "group": "h", "reference": {"x": 1, "y": 1}, "scores": {"old": {"x": 1, "y": 1}, "new": {"x": 1, "y": 1}}},
        {"id": "d", "group": "h", "reference": {"x": 1, "y": 1}, "scores": {"old": {"x": 1, "y": 1}, "new": {"x": 2, "y": 1}}},
    ]


def compare(data, **kwargs):
    return compare_grouped_reference(data, dimensions=["x", "y"], baseline="old", candidate="new", **kwargs)


def test_hand_computed_weighting_paired_ties_bounds_and_input_preservation():
    data = rows(); before = deepcopy(data)
    result = compare(data, score_bounds=(0, 2))
    assert result["policy"] == POLICY
    assert result["equal_group_mae"] == {"old": {"numerator": 1, "denominator": 2}, "new": {"numerator": 1, "denominator": 8}}
    assert result["candidate_minus_baseline_mae"] == {"numerator": -3, "denominator": 8}
    assert result["candidate_group_wins_ties_losses"] == {"wins": 1, "ties": 0, "losses": 1, "denominator": 2}
    x = result["pair_order_by_dimension"]["x"]
    assert x["paired_reference_strict_3x3"]["score_tie"]["agree"] == 1
    assert x["paired_reference_tied_2x2"]["score_tie"]["tie_broken"] == 1
    old = result["score_distributions"]["old"]["x"]
    assert old == {"n": 4, "distinct_levels": 2, "largest_equal_value_block": 2, "equal_unordered_pairs": 2,
                   "unordered_pair_denominator": 6, "at_lower_bound": 2, "at_upper_bound": 0}
    assert data == before
    # Common pair orientation and input order cannot change aggregates.
    renamed = deepcopy(data)
    for row in renamed: row["id"] = {"a": "z", "b": "w", "c": "v", "d": "u"}[row["id"]]
    assert compare(renamed[::-1], score_bounds=(0, 2)) == result


def test_exact_numeric_semantics_and_all_reference_ties_remain_explicit():
    data = rows()[:2]
    for row in data:
        row["reference"] = {"x": Decimal("0.1"), "y": Fraction(1, 10)}
        row["scores"] = {"old": {"x": 0.1, "y": Fraction(1, 10)}, "new": {"x": Decimal("0.1"), "y": Fraction(1, 10)}}
    result = compare(data)
    exact = (Fraction.from_float(0.1) - Fraction(1, 10)) / 2
    assert result["equal_group_mae"]["old"] == {"numerator": exact.numerator, "denominator": exact.denominator}
    assert result["equal_group_mae"]["new"]["numerator"] == 0
    assert result["pair_order_by_dimension"]["x"]["reference_strict_pairs"] == 0
    assert result["pair_order_by_dimension"]["x"]["reference_tied_pairs"] == 1
    assert result["score_distributions"]["old"]["x"]["at_lower_bound"] is None


def test_incomplete_or_invalid_inputs_do_not_silently_change_denominators():
    for change in (lambda r: r.pop(), lambda r: r[1].update(id="a"),
                   lambda r: r[0]["scores"]["new"].pop("x"),
                   lambda r: r[0]["reference"].update(x=None),
                   lambda r: r[0]["scores"]["old"].update(x=True),
                   lambda r: r[0]["scores"]["new"].update(x=math.inf)):
        data = rows(); change(data)
        with pytest.raises(ValueError): compare(data)
    with pytest.raises(ValueError): compare(rows(), score_bounds=(0, 1))
    with pytest.raises(ValueError): compare_grouped_reference(rows(), dimensions=["x", "x"], baseline="old", candidate="new")
