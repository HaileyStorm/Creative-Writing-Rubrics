"""Add prediction-constrained completion bounds to the v2 paired comparison.

This is an opt-in analysis of already bound, normalized cases. It does not
establish source provenance, prediction authenticity or study completion.
"""
from fractions import Fraction
from itertools import product

from compare_normalized_v2 import analyze as analyze_v2, _outward


def _credit(direction, reference):
    return Fraction(1, 2) if direction == 'TIE' else Fraction(direction == reference)


def _structural_bounds(cases):
    if not cases:
        return {'planned_pairs': 0, 'bounds': None}
    lower = upper = Fraction()
    for case in cases:
        a, b = case['ballots'].count('A'), case['ballots'].count('B')
        reference = 'A' if a >= 2 and a > b else 'B' if b >= 2 and b > a else None
        references = (reference,) if reference else ('A', 'B')
        baseline, candidate = case['baseline_direction'], case['candidate_direction']
        baselines = ('A', 'B', 'TIE') if baseline == 'UNAVAILABLE' else (baseline,)
        candidates = ('A', 'B', 'TIE') if candidate == 'UNAVAILABLE' else (candidate,)
        outcomes = [_credit(c, r) - _credit(b, r) for r, b, c in product(references, baselines, candidates)]
        lower += min(outcomes)
        upper += max(outcomes)
    return {'planned_pairs': len(cases),
            'bounds': [_outward(lower / len(cases), lower=True),
                       _outward(upper / len(cases), lower=False)],
            'interpretation': ('Extrema assume unresolved references eventually resolve A or B, '
                               'unavailable predictions can be A, B or TIE, and case completions '
                               'are unconstrained across cases. These are not confidence intervals.')}


def analyze(cases):
    """Retain v2 aggregates and add bounds using known prediction directions."""
    result = analyze_v2(cases)  # Validates the normalized inputs.
    result['policy'] = 'literarytaste_normalized_comparison_v3'
    result['overall']['paired_structural_bounds'] = _structural_bounds(cases)
    for source_set in result['by_source_set']:
        result['by_source_set'][source_set]['paired_structural_bounds'] = _structural_bounds(
            [c for c in cases if c['source_set'] == source_set])
        result['leave_one_source_set_out'][source_set]['paired_structural_bounds'] = _structural_bounds(
            [c for c in cases if c['source_set'] != source_set])
    result['limitations'].append('Structural bounds condition on known prediction directions and assume binary resolution of unresolved references; they are not confidence intervals.')
    return result
