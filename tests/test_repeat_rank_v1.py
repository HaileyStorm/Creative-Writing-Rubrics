"""Invented repeat matrices only; no research inputs or reference labels."""
from copy import deepcopy
from decimal import Decimal
from fractions import Fraction
import math

import pytest

from hbqrs.repeat_rank_v1 import (
    POLICY, compare_repeat_methods, compare_repeat_orders, per_item_leave_one_repeat_out,
)


def test_missing_bounds_respect_known_ties_and_shared_reader_support():
    # A beats B on the shared reader. A and C already tie on pass one.
    # B and C have no shared reader. D belongs to another group.
    ref = {"A": {"x": 4, "y": 1}, "B": {"x": 3}, "C": {"y": 2}, "D": {"x": 5}}
    first = {"A": 1, "B": 0, "C": 1, "D": 0}
    second = dict(first, A=None, C=None)
    report = compare_repeat_methods(
        {"partial": first, "full": first}, {"partial": second, "full": first}, ref,
        score_bounds={"partial": (0, 1), "full": (0, 1)}, shared_readers=True,
        groups=dict(A="one", B="one", C="one", D="two"), missing_bounds=True,
    )
    available = report["methods"]["partial"]["available"]
    assert available["net_stable"] is None
    assert available["missing_bounds"] == dict(
        strict_reference_pairs=2, incomplete_pairs=2, net_stable_low=0, net_stable_high=.5)


def test_competitor_coverage_cannot_hide_errors_or_create_cross_group_pairs():
    reference = dict(a=1, b=2, c=3, d=4)
    scores = {"full": dict(a=1, b=2, c=4, d=3), "partial": dict(a=0, b=1, c=0, d=1)}
    repeat = deepcopy(scores)
    repeat["partial"]["d"] = None
    options = dict(groups=dict(a="x", b="x", c="y", d="y"),
                   score_bounds={"full": (1, 4), "partial": (0, 1)})
    report = compare_repeat_methods(scores, repeat, reference, **options)
    full = report["methods"]["full"]
    assert full["available"]["net_stable"] == 0
    assert full["common"]["net_stable"] == 1
    assert full["common"]["ceiling"] == [1, 1]
    assert report["methods"]["partial"]["available"]["missing_scores"]["repeat_only"] == 1
    repeat["full"]["b"] = None
    report = compare_repeat_methods(scores, repeat, reference, **options)
    assert report["common_items"] == 2
    for method in report["methods"].values():
        assert method["common"]["rank_trials"] == 0
        assert method["common"]["first_credit"] is None
    # An excluded peer's missing grade must not mask a broken score.
    scores["full"]["d"] = 5
    with pytest.raises(ValueError, match="bounds"):
        compare_repeat_methods(scores, repeat, reference, **options)


def test_paired_errors_distinguish_corrections_from_lost_orders():
    reference = dict(a=1, b=2, c=3, d=4, e=5, f=6, g=7, h=7, i=None, j=8)
    groups = {k: str(i // 2) for i, k in enumerate(reference)}
    first = {"base": dict.fromkeys(reference, 0), "other": dict.fromkeys(reference, 0)}
    first["base"].update(a=1, c=1, f=1)
    first["other"].update(b=1, c=1, e=1)
    repeat = deepcopy(first)
    repeat["other"]["c"] = 0
    repeat["other"]["j"] = None
    opts = dict(score_bounds=dict.fromkeys(first, (0, 1)), groups=groups)
    report = compare_repeat_methods(first, repeat, reference, baseline="base", **opts)
    table = report["methods"]["other"]["common"].pop("transitions_from_baseline")
    assert sum(sum(row.values()) for row in table.values()) == 3
    assert table["wrong_twice"]["right_twice"] == 1
    assert table["wrong_twice"]["became_tied"] == 1
    assert table["right_twice"]["wrong_twice"] == 1
    assert report.pop("baseline") == "base"
    assert report == compare_repeat_methods(first, repeat, reference, **opts)


def test_repeat_orders_keep_unrated_items_and_penalize_stable_errors():
    first = {"a": 1, "b": 3, "c": 3, "unrated": 0, "missing": 2}
    second = {"missing": None, "unrated": 1, "c": 3, "b": 3, "a": 1}
    reference = {"a": 5, "b": 4, "c": 2, "unrated": None, "missing": 1}
    report = compare_repeat_orders(first, second, reference, score_bounds=(0, 3))
    assert report["rank_trials"] == 6 and report["missing_reference_pairs"] == 3
    assert report["missing_scores"]["repeat_only"] == 1
    assert report["outcomes"]["wrong_twice"] == 2
    assert report["outcomes"]["tied_twice"] == 1
    assert report["net_stable"] == -2/3 and report["first_credit"] == 1/6
    with pytest.raises(ValueError, match="Item IDs"):
        compare_repeat_orders(first, second, {"a": 5}, score_bounds=(0, 3))


def test_mixing_readings_can_undo_a_repeated_order_or_break_two_ties():
    a = dict(a=2, b=1, c=1, d=2, e=1, f=1, g=2, h=2, i=1, j=3)
    b = dict(a=4, b=3, c=2, d=3, e=3, f=3, g=2, h=2, i=2, j=4)
    refs = dict(a=2, b=1, c=2, d=1, e=1, f=2, g=1, h=None, i=1, j=2)
    groups = {k: str(n//2) for n, k in enumerate(a)}
    report = compare_repeat_methods({"full": a, "partial": a}, {"full": b, "partial": dict(b, j=None)},
                                    refs, groups=groups, score_bounds=dict.fromkeys(("full", "partial"), (1, 4)),
                                    cross_readings=True)["methods"]["full"]
    available = report["available"]["cross_readings"]
    assert available["all_pairs"] == dict(separated=1, can_tie=1, can_reverse=2, always_tied=1)
    assert available["wrong_twice"]["can_tie"] == available["tied_twice"]["can_reverse"] == 1
    assert available["right_twice"]["separated"] == available["right_twice"]["can_reverse"] == 1
    assert report["common"]["cross_readings"]["right_twice"]["separated"] == 0


def test_shared_readers_can_reverse_panel_means_and_have_cyclic_preferences():
    # A beats B, B beats C, C beats A. D has no shared reader.
    refs = {"a": {"ab": 2, "ca": 1}, "b": {"ab": 1, "bc": 7},
            "c": {"bc": 6, "ca": 2}, "d": {"ab": None, "d": 7}}
    scores = {"base": dict(a=3, b=2, c=1, d=0), "other": dict(a=2, b=3, c=1, d=None)}
    reports = compare_repeat_methods(scores, scores, refs, baseline="base", shared_readers=True,
                                     score_bounds=dict.fromkeys(scores, (0, 3)))["methods"]
    base = reports["base"]["available"]
    assert base["shared_reader_pairs_by_count"] == {0: 3, 1: 3}
    assert base["missing_reference_pairs"] == 3 and base["ranks"]["stable_strict"] == 6
    assert base["first_credit"] == 2/3 and base["net_stable"] == 1/3
    other = reports["other"]["common"]
    assert other["transitions_from_baseline"]["right_twice"]["wrong_twice"] == 1
    assert other["shared_reader_pairs_by_count"] == {1: 3}


def test_shared_readers_use_mean_difference_not_majority_or_unpaired_ratings():
    scores = dict(a=2, b=1)
    refs = dict(a=dict(x=2, y=2, z=1, extra=7), b=dict(x=1, y=1, z=3))
    result = compare_repeat_orders(scores, scores, refs, score_bounds=(1, 2), shared_readers=True)
    assert result["tied_reference_pairs"] == 1 and result["net_stable"] is None
    with pytest.raises(ValueError, match="reader IDs"):
        compare_repeat_orders(scores, scores, scores, score_bounds=(1, 2), shared_readers=True)


def test_constant_scores_do_not_earn_strict_stability():
    scores = {"a": 10, "b": 10}
    report = compare_repeat_orders(scores, scores, {"a": 1, "b": 2}, score_bounds=(0, 10))
    assert report["ceiling"] == [2, 2] and report["net_stable"] == 0
    assert report["ranks"]["stable_strict"] == 0
    tied = compare_repeat_orders(scores, scores, scores, score_bounds=(0, 10))
    assert tied["net_stable"] is None and tied["first_credit"] is None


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
