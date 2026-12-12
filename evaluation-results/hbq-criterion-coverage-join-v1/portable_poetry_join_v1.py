"""Add saved poetry criterion counts to the selected research census.

This reads aggregate counts and prior indexes, not poems or human ratings.
IDs are lexical joins only and do not prove same leaf definitions or contexts.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path


def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Saved source differs: ' + path.name)
    return json.loads(raw)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--poetry', type=Path, required=True)
    parser.add_argument('--fiction', type=Path, required=True)
    parser.add_argument('--historical', type=Path, required=True)
    args = parser.parse_args()
    pins = {'poetry_aggregate': '685836e74091ec0e618dd0af9154718b3a26b59d068f89561d53e0ae827af94a', 'fiction_index': '35d3a2226f1ccf99d5602f6f7ae2d62f369b8d8db92416a6155d349af7b4c83e', 'historical_index': 'b066fe7200b068ebae1817563b0bcb92ff13300823d56aeb135c8c334f22374d'}
    source = read(args.poetry, pins['poetry_aggregate'])
    fiction = read(args.fiction, pins['fiction_index'])
    history = read(args.historical, pins['historical_index'])
    aggregate = source['aggregate']
    states = aggregate['criterion_state_frequencies']
    if (source['state'] != 'retrospective_model_record_mechanics_only' or aggregate['cases'] != 11
            or len(states) != aggregate['scored_unique_criterion_ids']
            or any(sum(counts.values()) != 11 for counts in states.values())):
        raise ValueError('Poetry source scope or counts differ')
    p, f, h = set(states), set(fiction['criteria']), set(history['criteria'])
    result = {'policy': 'cwr_poetry_fiction_criterion_join_v1',
        'source_sha256': pins,
        'poetry': {'completed_cases': aggregate['cases'], 'original_selected_cases': 12,
                   'excluded_failed_case': 1, 'scored_criterion_id_strings': len(p),
                   'scored_criterion_positions': sum(sum(v.values()) for v in states.values()),
                   'all_configured_question_positions': aggregate['counts']['configured_questions'],
                   'supplemental_positions': aggregate['counts']['supplemental']},
        'id_string_intersections': {'poetry_fiction': len(p & f), 'poetry_historical': len(p & h),
                                    'all_three': len(p & f & h), 'poetry_not_in_either': len(p - f - h)},
        'criteria': {q: {'poetry_states': states[q], 'fiction_id_present': q in f,
                         'historical_cohorts': sorted(history['criteria'].get(q, {}))} for q in sorted(p)},
        'limitations': ['Selected already-opened development snapshots; one poetry case remains failed and excluded.',
                        'Question ID equality does not prove equal wording, activation, context, version or scoring.',
                        'Supplemental and scored positions are different categories; no additional vote or contact is inferred.',
                        'Cohorts can overlap and this is not a complete corpus or authenticated provider history.']}
    raw = (json.dumps(result, sort_keys=True, indent=2) + '\n').encode()
    import sys
    sys.stdout.buffer.write(raw)

if __name__ == '__main__':
    main()
