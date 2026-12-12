"""Join saved PsychDepth criterion counts to historical ID coverage.

This reads only previously qualified local score reports and metadata. The
join is by ID string, not a claim that wording, context or scoring match.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path



def load(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Input hash differs: ' + path.name)
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint-index', type=Path, required=True)
    parser.add_argument('--checkpoint-sha256', required=True)
    parser.add_argument('--historical-index', type=Path, required=True)
    parser.add_argument('--historical-sha256', required=True)
    parser.add_argument('--score-root', type=Path, required=True,
                        help='Directory containing case-NNN/cwr-run/score.json')
    args = parser.parse_args()
    index = load(args.checkpoint_index, args.checkpoint_sha256)
    history = load(args.historical_index, args.historical_sha256)
    if index['policy'] != 'cwr_psychdepth_checkpoint_census_v1' or not index['cases']:
        raise ValueError('Unexpected saved census population')
    cases = {c['case']: c for c in index['cases']}
    if len(cases) != len(index['cases']):
        raise ValueError('Duplicate case')
    positions = defaultdict(list)
    for batch in index['batch_positions']:
        if batch['case'] not in cases:
            raise ValueError('Batch does not belong to a selected case')
        positions[batch['case']].extend(batch['question_ids'])
    criteria = defaultdict(Counter)
    totals = Counter()
    for case, meta in sorted(cases.items()):
        report = load(args.score_root / f'case-{case:03d}' / 'cwr-run' / 'score.json', meta['score_sha256'])
        if report['status'] != meta['status']:
            raise ValueError('Score status differs')
        questions = [q for section in ('domains', 'penalties') for group in report[section] for q in group['questions']]
        questions += [q for section in ('hard_gates', 'supplemental') for q in report[section]]
        ids = [q['question_id'] for q in questions]
        if (len(ids) != meta['criterion_count'] or len(ids) != len(set(ids))
                or len(positions[case]) != len(ids) or set(positions[case]) != set(ids)):
            raise ValueError('Report and indexed batch criteria differ')
        for q in questions:
            criteria[q['question_id']][q['verdict']] += 1
            totals[q['verdict']] += 1
    if len(criteria) != index['distinct_criterion_ids'] or dict(totals) != index['criterion_state_counts']:
        raise ValueError('Selected criterion or state counts differ from prior census')
    old = set(history['criteria'])
    result = {
        'policy': 'cwr_psychdepth_historical_criterion_join_v1',
        'sources': {'psychdepth_checkpoint_index_sha256': args.checkpoint_sha256, 'historical_criterion_index_sha256': args.historical_sha256},
        'scope': {'cases': len(cases), 'batch_positions': len(index['batch_positions']),
                  'psychdepth_criterion_ids': len(criteria), 'historical_criterion_ids': len(old),
                  'shared_id_strings': len(set(criteria) & old), 'psychdepth_only_id_strings': len(set(criteria) - old),
                  'historical_only_id_strings': len(old - set(criteria)), 'psychdepth_states': dict(sorted(totals.items()))},
        'criteria': {key: {'psychdepth_states': dict(sorted(value.items())),
                            'historical_cohorts': sorted(history['criteria'].get(key, {}))}
                     for key, value in sorted(criteria.items())},
        'limitations': ['Previously qualified selected saved reports, not a new judgment or exhaustive census.',
                        'Identical criterion ID strings do not establish identical wording, version, activation, context or scoring.',
                        'Cases and historical cohorts can overlap; counts are not independent votes or provider contacts.',
                        'Local hashes and saved checkpoints do not authenticate provider or establish settlement.'],
    }
    raw = (json.dumps(result, indent=2, sort_keys=True) + '\n').encode('utf-8')
    import sys
    sys.stdout.buffer.write(raw)


if __name__ == '__main__':
    main()
