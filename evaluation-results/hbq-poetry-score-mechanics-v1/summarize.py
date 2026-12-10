"""Project the published score-mechanics observations from the local aggregate."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

EXPECTED = '685836e74091ec0e618dd0af9154718b3a26b59d068f89561d53e0ae827af94a'
VIEWS = ('original', 'reported_lower', 'equal_eight_domains',
         'drop_task_renormalize', 'holistic_only')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--aggregate', type=Path, required=True)
    args = parser.parse_args()
    raw = args.aggregate.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise ValueError('Aggregate hash differs')
    report = json.loads(raw)
    if report['policy'] != 'poetry_completed_score_mechanics_descriptive_v1':
        raise ValueError('Aggregate policy differs')
    aggregate = report['aggregate']
    output = {'cases': aggregate['cases'], 'counts': aggregate['counts'],
              'fixed_domain_vector_geometry': aggregate['fixed_domain_vector_geometry'],
              'effective_state_changes': aggregate['effective_state_changes'],
              'domain_summary': {name: aggregate['domain_summary'][name]
                                 for name in ('task', 'image', 'sound', 'form', 'mechanics')},
              'criterion_state_frequency_profiles': aggregate['criterion_state_frequency_profiles'],
              'views': {name: {key: aggregate['score_views'][name][key]
                               for key in ('distinct', 'pairs', 'original_tied_pairs',
                                           'changed_pair_relations', 'histogram')}
                        for name in VIEWS}}
    print(json.dumps(output, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
