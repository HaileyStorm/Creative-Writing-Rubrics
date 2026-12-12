"""Add matched candidate-minus-baseline credit to normalized LiteraryTaste v1.

This consumes already bound private case records. It does not read or validate
references, predictions, native receipts, or a collection boundary.
"""
from fractions import Fraction
import math

from compare_normalized_v1 import analyze as analyze_v1


def _outward(value, *, lower):
    rounded = float(value)
    represented = Fraction.from_float(rounded)
    if (lower and represented > value) or (not lower and represented < value):
        return math.nextafter(rounded, -math.inf if lower else math.inf)
    return rounded


def _paired(cases):
    deltas = []
    for case in cases:
        a = case['ballots'].count('A')
        b = case['ballots'].count('B')
        reference = 'A' if a >= 2 and a > b else 'B' if b >= 2 and b > a else None
        baseline, candidate = case['baseline_direction'], case['candidate_direction']
        if reference is None or 'UNAVAILABLE' in (baseline, candidate):
            continue
        def credit(direction):
            return Fraction(1, 2) if direction == 'TIE' else Fraction(direction == reference)
        deltas.append(credit(candidate) - credit(baseline))
    total, matched = len(cases), len(deltas)
    signed = sum(deltas, Fraction())
    missing = total - matched
    return {
        'planned_pairs': total,
        'matched_pairs': matched,
        'unavailable_pairs': missing,
        'matched_candidate_minus_baseline': float(signed / matched) if matched else None,
        'matched_signed_credit_sum': {'numerator': signed.numerator, 'denominator': signed.denominator},
        'full_planned_outer_bounds': [_outward((signed - missing) / total, lower=True), _outward((signed + missing) / total, lower=False)] if total else None,
        'interpretation': 'Credit is 1 for a matching direction, 0 for a mismatch and 0.5 for a tie. Missing pair differences are bounded independently by -1 and +1; bounds are descriptive, not confidence intervals.',
    }


def analyze(cases):
    """Return v1 aggregates plus matched credit contrasts; preserve v1 behavior."""
    result = analyze_v1(cases)
    result['policy'] = 'literarytaste_normalized_comparison_v2'
    result['overall']['paired_credit_contrast'] = _paired(cases)
    for source_set in result['by_source_set']:
        result['by_source_set'][source_set]['paired_credit_contrast'] = _paired([c for c in cases if c['source_set'] == source_set])
        result['leave_one_source_set_out'][source_set]['paired_credit_contrast'] = _paired([c for c in cases if c['source_set'] != source_set])
    result['limitations'].append('The paired contrast uses the same available pairs only; source-set resampling is not independent human confirmation.')
    return result
