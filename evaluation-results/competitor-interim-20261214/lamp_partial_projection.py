"""Project the retained LAMP partial aggregate without identifiers or source prose."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

EXPECTED = '1e5a0fdc6320032e25aa48f00a30ab4415d2c26fda1049339096fccabb4a7a7d'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('aggregate', type=Path)
    args = parser.parse_args()
    raw = args.aggregate.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise ValueError('Retained LAMP aggregate hash differs')
    data = json.loads(raw)
    if data['policy'] != 'lamp_direct_owner_terminal_stop_partial_analysis_v1':
        raise ValueError('Unexpected LAMP policy')
    result = {
        'policy': 'lamp_partial_matched_public_projection_v1',
        'source_aggregate_sha256': EXPECTED,
        'planned_groups': data['planned_groups'],
        'complete_groups': data['complete_groups'],
        'planned_majority_pairs_per_arm': data['planned_majority_pairs_per_arm'],
        'observed_majority_pairs_per_arm': data['observed_majority_pairs_per_arm'],
        'availability_conditioned_arm_credit': data['availability_conditioned_arm_credit'],
        'availability_conditioned_compact_minus_cwr': data['availability_conditioned_delta'],
        'planned_compact_minus_cwr_completion_bounds': data['planned_delta_bounds'],
        'score_distributions_all_four_admitted_profiles': data['secondary']['native_score_distributions'],
        'limits': ['One of five planned groups completed; missing-data bounds are not confidence intervals.',
                   'Historical development exposure, dependent pairs and source-assessor uncertainty limit interpretation.',
                   'Four-profile score distributions are not the three-case matched comparison.',
                   'No provider authenticity, remote settlement, independent confirmation or promotion is implied.'],
    }
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
