import pytest

from hbqrs.chapter_sensitivity import chapter_difference_bounds
from hbqrs import HBQError


def test_omissions_keep_known_sides_and_distinguish_a_real_zero():
    zero = {"score": {"lower": 0, "observed": 0, "upper": 0}}
    high = {"score": {"lower": 70, "observed": 80, "upper": 90}}
    unknown = {"score": None, "unobserved_bounds": {"lower": 10, "upper": 30}}
    a = {"one": zero, "two": high, "three": None}
    b = {"three": None, "two": unknown, "one": high}
    report = chapter_difference_bounds(a, b)
    assert report["paired_difference"] == {"lower": 70, "observed": 80, "upper": 90}
    assert report["revision_missing"] == {"omitted": 1, "unobserved": 1}
    assert report["remaining_mean_to_tie"] == -40
    assert report["remaining_mean_bounds"] == [-90, 30]
    assert report["full_mean_bounds"] == pytest.approx([-110/3, 50])
    assert chapter_difference_bounds({"x": None}, {"x": zero})["paired_difference"] is None
    with pytest.raises(HBQError, match="roster"):
        chapter_difference_bounds(a, {"one": high})
    with pytest.raises(HBQError, match="Restricted"):
        chapter_difference_bounds(a, dict(b, one=dict(high, score_status="PROVISIONAL")))
