"""Behavioral check of the complete two-order interpretation."""
import unittest

from hbqrs.pairwise_order_v1 import reconcile_pairwise_orders


class PairwiseOrderTests(unittest.TestCase):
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
