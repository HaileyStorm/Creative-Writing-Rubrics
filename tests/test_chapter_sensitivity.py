import pytest

from hbqrs.chapter_sensitivity import chapter_difference_bounds, compare_scope_verdicts
from hbqrs import HBQError


def test_scope_changes_align_labels_and_do_not_count_abstentions_as_no():
    a = dict(pace="NO", voice="CANNOT_ASSESS", task="YES")
    b = dict(pace="YES", voice="YES", task="YES")
    slow, fast = dict(pace="NO", voice="YES"), dict(pace="YES", voice="YES")
    report = compare_scope_verdicts(a, b, original_chapters={"one": fast, "two": slow},
                                    revision_chapters={"two": slow, "one": slow})
    assert report["changes"] == {"pace": {"whole": 1, "chapters": {"one": -1, "two": 0}}}
    assert report["missing_from_some_bank"] == report["shared_unassessed"] == 1
    with pytest.raises(HBQError, match="rosters"):
        compare_scope_verdicts(a, b, original_chapters={"one": fast}, revision_chapters={"two": slow})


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
