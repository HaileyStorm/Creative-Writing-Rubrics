"""Project aggregate-only results from two retained, hash-bound analyses."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path

PINS = {
    'midpoint': '5158c4760a0160c9d85368a74f8aab85cb1a1f7553bf054c6efa847f2221015d',
    'distribution': 'f953ff48e2a5fc92ebf65dd3679705189e0b21f65d495aa2a3ad8028cbbb6647',
}


def load(path, pin):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError('Source aggregate differs')
    return json.loads(raw)


def frac(value):
    return Fraction(value['numerator'], value['denominator'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--midpoint', type=Path, required=True)
    parser.add_argument('--distribution', type=Path, required=True)
    args = parser.parse_args()
    m = load(args.midpoint, PINS['midpoint'])
    d = load(args.distribution, PINS['distribution'])
    if (m['policy'] != 'hanna_matched10_posthoc_fixed_normalized_midpoint_v1'
            or d['policy'] != 'hanna_matched10_native_scale_floor_ceiling_descriptive_v1'
            or m['analyzed_items'] != 10 or m['analyzed_prompt_groups'] != 7
            or d['frame']['completed_numeric_paired_items'] != 10
            or m['frozen_study_sha256'] != d['frozen_study_sha256']):
        raise ValueError('Cohort or source policy differs')
    means = {k: round(float(frac(v)), 6) for k, v in m['equal_dimension_aggregate_mae'].items()}
    per_dimension = {arm: {dimension: round(float(frac(value)), 6)
                           for dimension, value in fields.items()}
                     for arm, fields in m['equal_prompt_group_item_mae_by_dimension'].items()}
    if not all(per_dimension['fixed_midpoint'][dim] < per_dimension[arm][dim]
               for dim in per_dimension['fixed_midpoint'] for arm in ('cwr', 'compact')):
        raise ValueError('Dimension comparison differs')
    summaries = {}
    for arm, source in d['arms'].items():
        summaries[arm] = {key: source[key] for key in (
            'n', 'distinct_values', 'exact_floor', 'exact_ceiling',
            'near_floor_5pct_inclusive', 'near_ceiling_5pct_inclusive',
            'largest_tie', 'tied_unordered_pairs', 'unordered_pair_denominator')}
        summaries[arm].update({key: float(frac(source[key])) for key in
                               ('native_minimum', 'native_maximum', 'minimum', 'maximum')})
    result = {
        'policy': 'hanna_matched10_public_aggregate_projection_v1',
        'source_aggregate_sha256': PINS,
        'planned_items': 12, 'completed_items': 10, 'planned_prompt_groups': 8,
        'completed_prompt_groups': 7, 'reference_dimensions': 6,
        'equal_group_equal_dimension_normalized_mae': means,
        'equal_group_normalized_mae_by_dimension': per_dimension,
        'native_scale_distributions': summaries,
        'limits': [
            'Post-hoc, previously exposed, availability-selected development cohort; two cases are missing.',
            'Overall model scores and six human dimensions are different constructs; affine mapping is not calibration.',
            'Scalar framing differs; the midpoint cannot discriminate between stories.',
            'Shared groups and raters make item and pair observations dependent.',
            'Projection does not reproduce original scoring or independently authenticate native/provider execution.',
            'Not prospective confirmation, a population comparison or a candidate promotion.',
        ],
    }
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
