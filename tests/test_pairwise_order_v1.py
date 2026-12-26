"""Behavioral check of the complete two-order interpretation."""
import unittest

from hbqrs.pairwise_order_v1 import (
    reconcile_pairwise_orders, reconcile_repeated_orders, reconcile_revision_orders,
)


class PairwiseOrderTests(unittest.TestCase):
    def test_change_explanation_tracks_edits_not_display_slots(self):
        good = dict(grounded=True, change="better", voice="kept", defect="no")
        bad = dict(good, change="worse", voice="unclear", defect="yes")
        first = dict(choice="A", A=good, B=bad)
        second = dict(choice="A", A=good, B=good)
        args = dict(forward_repeat=first, reverse_repeat=dict(second, B={"grounded": False}))
        report = reconcile_revision_orders(first, second, explain_changes=True, **args)
        changes = report.pop("assessment_changes")
        self.assertEqual(report, reconcile_revision_orders(first, second, **args))
        b = changes["ORIGINAL_B"]
        self.assertEqual(b["change"]["fixed_order"], ["same", "same"])
        self.assertEqual(b["change"]["swapped_order"], ["better_to_worse"]*2)
        self.assertEqual(b["voice"]["fixed_order"], ["unclear", "same"])
        self.assertEqual(changes["ORIGINAL_A"]["defect"]["swapped_order"], ["same", "unavailable"])

    def test_preferred_edit_can_still_fall_short_of_original(self):
        a = dict(grounded=True, change="level", voice="kept", defect="no")
        b = dict(a, change="worse", defect="yes")
        first = dict(choice="A", A=a, B=b)
        second = dict(choice="B", A=b, B=a)

        def reconcile(last):
            return reconcile_revision_orders(first, second, forward_repeat=first, reverse_repeat=last)

        result = reconcile(second)
        self.assertEqual(result["preference"]["status"], "ORIGINAL_A")
        self.assertEqual(result["consistent_improvements"], [])
        self.assertEqual(result["against_draft"]["ORIGINAL_B"]["defect_yes"], 4)
        a["change"] = "better"
        self.assertEqual(reconcile(second)["consistent_improvements"], ["ORIGINAL_A"])
        for last in (None, dict(second, B=dict(a, grounded=False))):
            result = reconcile(last)
            self.assertEqual(result["preference"]["status"], "INCOMPLETE")
            self.assertEqual(result["consistent_improvements"], [])
        self.assertEqual(reconcile(dict(second, B=dict(a, voice="lost")))["consistent_improvements"], [])

    def test_fixed_order_repeat_does_not_override_position_bias(self):
        report = reconcile_repeated_orders("A", "A", forward_repeat="A", reverse_repeat="A")
        self.assertEqual(report["status"], "MIXED")
        self.assertEqual(report["swapped_order"], ["both_first", "both_first"])
        self.assertEqual(set(report["fixed_order"].values()), {"same_strict"})

    def test_repeated_order_requires_four_assessments(self):
        for pair, status in [(("B", "A"), "ORIGINAL_B"), (("TIE", "TIE"), "TIE"),
                             (("B", "TIE"), "MIXED"), ((None, "CANNOT_ASSESS"), "INCOMPLETE")]:
            report = reconcile_repeated_orders(*pair, forward_repeat=pair[0], reverse_repeat=pair[1])
            self.assertEqual(report["status"], status)
        result = reconcile_repeated_orders("A", "B", forward_repeat="B", reverse_repeat="A")
        self.assertEqual(result["status"], "MIXED")
        self.assertEqual(set(result["fixed_order"].values()), {"reversal"})

    def test_all_observed_choices_and_missing_orders(self):
        expected = {
            "A": ("ORDER_DISCORDANT", "ORIGINAL_A", "ORDER_DISCORDANT", "CA_MIXED"),
            "B": ("ORIGINAL_B", "ORDER_DISCORDANT", "ORDER_DISCORDANT", "CA_MIXED"),
            "TIE": ("ORDER_DISCORDANT", "ORDER_DISCORDANT", "TIE", "CA_MIXED"),
            "CANNOT_ASSESS": ("CA_MIXED", "CA_MIXED", "CA_MIXED", "CA_BOTH"),
        }
        choices = ("A", "B", "TIE", "CANNOT_ASSESS")
        for forward, statuses in expected.items():
            for reverse, status in zip(choices, statuses):
                result = reconcile_pairwise_orders(forward, reverse)
                self.assertEqual((result["forward"], result["reverse"], result["status"]),
                                 (forward, reverse, status))
        self.assertEqual(reconcile_pairwise_orders(None, None)["status"], "MISSING_BOTH")
        self.assertEqual(reconcile_pairwise_orders(None, "CANNOT_ASSESS")["status"], "MISSING_ONE")
        self.assertEqual(reconcile_pairwise_orders("A", None)["status"], "MISSING_ONE")
        for invalid in ("a", "", True, 0):
            with self.assertRaises(ValueError):
                reconcile_pairwise_orders(invalid, "A")


if __name__ == "__main__":
    unittest.main()
