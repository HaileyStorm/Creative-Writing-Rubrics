"""Invented inputs only; standalone behavioral checks, no research artifacts."""
from copy import deepcopy
from decimal import Decimal
from fractions import Fraction as F
import unittest
from grouped_scalar_controls import POLICY, compare_grouped_scalar_controls as compare


class GroupedControls(unittest.TestCase):
    def test_unequal_groups_exact_win_tie_loss_and_no_silent_missingness(self):
        rows = []
        for group, size in enumerate((1, 2, 3)):
            for item in range(size):
                reference = {'x': 1 if group == 0 else 0, 'y': 3 if group == 0 else 0}
                model = dict(reference) if group == 0 else {'x': 2 if group == 2 else 0, 'y': 0}
                rows.append({'id': f'private-item-{group}-{item}', 'group': f'private-group-{group}', 'reference': reference,
                             'scores': {'model': model, 'same_as_control': {'x': 0, 'y': 0}}})
        before = deepcopy(rows)
        out = compare(rows, dimensions=['x', 'y'], arms=['model', 'same_as_control'], fixed_scalar=0)
        self.assertEqual(out['policy'], POLICY)
        self.assertEqual(out['control']['equal_dimension_aggregate_mae'], {'numerator': 2, 'denominator': 3})
        model = out['comparisons']['model']
        self.assertEqual(model['mae_by_dimension'], {'x': {'numerator': 2, 'denominator': 3}, 'y': {'numerator': 0, 'denominator': 1}})
        self.assertEqual(model['equal_dimension_aggregate_mae'], {'numerator': 1, 'denominator': 3})
        self.assertEqual(model['arm_minus_control_aggregate_mae'], {'numerator': -1, 'denominator': 3})
        self.assertEqual(model['group_wins_ties_losses'], {'wins': 1, 'ties': 1, 'losses': 1, 'denominator': 3})
        self.assertEqual(out['comparisons']['same_as_control']['group_wins_ties_losses'], {'wins': 0, 'ties': 3, 'losses': 0, 'denominator': 3})
        self.assertEqual(out['group_size_counts'], {1: 1, 2: 1, 3: 1})
        # Independently pool the six item errors: a different estimand.
        pooled_control = sum((abs(F(value)) for row in rows for value in row['reference'].values()), F())/len(rows)/2
        pooled_model = sum((abs(F(row['scores']['model'][d])-row['reference'][d]) for row in rows for d in ('x', 'y')), F())/len(rows)/2
        self.assertEqual((pooled_control, pooled_model), (F(1, 3), F(1, 2)))
        self.assertNotEqual(out['control']['equal_dimension_aggregate_mae'], {'numerator': pooled_control.numerator, 'denominator': pooled_control.denominator})
        self.assertNotEqual(model['equal_dimension_aggregate_mae'], {'numerator': pooled_model.numerator, 'denominator': pooled_model.denominator})
        self.assertEqual(compare(rows[::-1], dimensions=['x', 'y'], arms=['model', 'same_as_control'], fixed_scalar=0), out)
        self.assertEqual(rows, before); self.assertNotIn('private-item-', str(out)); self.assertNotIn('private-group-', str(out))
        for mutation in (lambda r: r[0]['scores']['model'].pop('x'), lambda r: r[0]['reference'].update(x=None),
                         lambda r: r[1].update(id=r[0]['id']), lambda r: r[0]['scores'].pop('same_as_control')):
            bad = deepcopy(rows); mutation(bad)
            with self.assertRaises(ValueError): compare(bad, dimensions=['x', 'y'], arms=['model', 'same_as_control'], fixed_scalar=0)

    def test_exact_numeric_policy_and_nonfinite_boolean_rejection(self):
        rows = [{'id': 'a', 'group': 'g', 'reference': {'q': Decimal('0.1')}, 'scores': {'arm': {'q': 0.1}}}]
        out = compare(rows, dimensions=['q'], arms=['arm'], fixed_scalar=F(1, 10))
        delta = F.from_float(0.1)-F(1, 10)
        self.assertEqual(out['control']['equal_dimension_aggregate_mae'], {'numerator': 0, 'denominator': 1})
        self.assertEqual(out['comparisons']['arm']['equal_dimension_aggregate_mae'], {'numerator': delta.numerator, 'denominator': delta.denominator})
        for value in (True, float('nan'), float('inf'), Decimal('NaN'), Decimal('Infinity'), '1', None):
            with self.assertRaises(ValueError): compare(rows, dimensions=['q'], arms=['arm'], fixed_scalar=value)
            bad = deepcopy(rows); bad[0]['scores']['arm']['q'] = value
            with self.assertRaises(ValueError): compare(bad, dimensions=['q'], arms=['arm'], fixed_scalar=0)


if __name__ == '__main__': unittest.main()
