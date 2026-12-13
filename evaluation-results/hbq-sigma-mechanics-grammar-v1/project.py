"""Project two retained private aggregates into a public summary."""
import argparse
import hashlib
import json
from pathlib import Path

PRIMARY = '7fe498470a46d7651054b9823444642a1fb4577b27ec1448946ba3662fc5dea6'
OVERLAP = '49859a15a11feea6d1b427bb9b7e21cd9bec45962466b75c69d7677be2654fb7'

def load(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Private aggregate does not match its pinned bytes')
    return json.loads(raw)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('primary', type=Path)
    parser.add_argument('overlap', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = load(args.primary, PRIMARY)
    overlap = load(args.overlap, OVERLAP)
    a = result['aggregate']
    public = {
        'policy': 'sigma_mechanics_grammar_development_v1',
        'source_aggregate_sha256': PRIMARY,
        'source_overlap_sha256': OVERLAP,
        'planned_responses': a['planned_responses'],
        'planned_pairs': a['planned_pairs'],
        'reference_cases': a['reference_cases'],
        'pair_reference_states': a['pair_reference_states'],
        'common_eligible_strict_pairs': a['common_eligible_strict_pairs'],
        'missing_prediction_pairs_all': a['missing_prediction_pairs_all'],
        'common_pair_outcomes': a['common_pair_outcomes'],
        'common_pair_credit': a['common_pair_credit'],
        'paired_cwr_minus_direct': a['paired_cwr_minus_direct'],
        'previous_study_overlap': {k: overlap[k] for k in (
            'old_cases', 'new_cases', 'shared_response_ids', 'shared_prompt_ids',
            'new_pairs_with_both_responses_in_old_selection',
            'new_pairs_with_one_response_in_old_selection')},
    }
    raw = (json.dumps(public, sort_keys=True, indent=2) + '\n').encode('utf-8')
    args.output.write_bytes(raw)
    print(hashlib.sha256(raw).hexdigest())

if __name__ == '__main__':
    main()
