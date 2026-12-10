"""Recalculate descriptive repeat prevalence from previously published counts."""
from fractions import Fraction
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / 'ttcw-procedure-products-synthetic-stress-v1' / 'aggregate-counts.json'
CATEGORIES = ('YES', 'NO', 'CANNOT_ASSESS')


def summarize(matrix):
    if set(matrix) != set(CATEGORIES):
        raise ValueError('Unexpected first-repeat categories')
    if any(set(matrix[first]) != set(CATEGORIES) for first in CATEGORIES):
        raise ValueError('Unexpected second-repeat categories')
    if any(type(n) is not int or n < 0 for row in matrix.values() for n in row.values()):
        raise ValueError('Counts must be nonnegative integers')
    total = sum(sum(row.values()) for row in matrix.values())
    if total == 0:
        raise ValueError('No observed pairs')
    first = {key: sum(matrix[key].values()) for key in CATEGORIES}
    second = {other: sum(matrix[key][other] for key in CATEGORIES) for other in CATEGORIES}
    agreement = Fraction(sum(matrix[key][key] for key in CATEGORIES), total)
    expected = Fraction(sum(first[k] * second[k] for k in CATEGORIES), total * total)
    kappa = None if expected == 1 else (agreement - expected) / (1 - expected)
    return {
        'available_repeat_pairs': total,
        'first_repeat': first,
        'second_repeat': second,
        'matching_assessed': matrix['YES']['YES'] + matrix['NO']['NO'],
        'matching_abstentions': matrix['CANNOT_ASSESS']['CANNOT_ASSESS'],
        'observed_agreement': float(agreement),
        'marginal_expected_agreement': float(expected),
        'nominal_kappa': None if kappa is None else float(kappa),
    }


def main():
    data = json.loads(SOURCE.read_text(encoding='utf-8'))
    rows = data['repeat_transitions_repeat1_to_repeat2']
    result = {arm: summarize(rows[arm]) for arm in ('historical', 'candidate')}
    for row in result.values():
        if row['available_repeat_pairs'] + data['unavailable_repeat_pairs_per_arm'] != data['planned_repeat_pairs_per_arm']:
            raise ValueError('Repeat denominator differs')
    print(json.dumps({'policy': 'ttcw_repeat_prevalence_sensitivity_v1',
                      'planned_pairs_per_arm': data['planned_repeat_pairs_per_arm'],
                      'missing_pairs_per_arm': data['unavailable_repeat_pairs_per_arm'],
                      'arms': result}, sort_keys=True, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()