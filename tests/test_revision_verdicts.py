"""A tied score can conceal a repair, a regression and an unresolved defect."""
import pytest

from hbqrs.core import HBQError
from hbqrs.revision_verdicts import compare_revision_verdicts


def test_balanced_edits_and_unconfirmed_changes():
    before = dict(date="NO", speaker="YES", setting="NO", motive="NO", source="NO", tone="NO")
    after = dict.fromkeys(reversed(before), "YES")
    after.update(speaker="NO", setting="NO")
    result = compare_revision_verdicts(
        before, after, original_repeat=dict(before, source=None),
        revision_repeat=dict(after, motive="NO", tone="NOT_APPLICABLE"),
    )
    assert result["repaired"] == ["date"]
    assert result["new_failure"] == ["speaker"]
    assert result["still_fails"] == ["setting"]
    assert result["disputed"] == ["motive"]
    assert result["missing"] == ["source"]
    assert result["unassessed"] == ["tone"]


def test_dropped_check_is_not_a_repair():
    before = dict(date="NO", speaker="YES")
    with pytest.raises(HBQError, match="roster"):
        compare_revision_verdicts(before, {"speaker":"YES"},
                                  original_repeat=before, revision_repeat=before)
