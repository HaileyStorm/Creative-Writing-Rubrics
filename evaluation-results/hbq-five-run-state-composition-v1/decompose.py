"""Summarize the public five-run leaf labels without treating pairs as independent."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

SOURCE_SHA = '91a629730f990dbfbaa30d077abd2baea4143a6202b11ee0877158ab5f40968a'
STATES = ('YES', 'NO', 'CANNOT_ASSESS', 'NOT_APPLICABLE')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError('Input does not match the published five-run leaf file')
    rows = json.loads(raw)['leaves']
    if len(rows) != 178 or len({r['question_id'] for r in rows}) != 178:
        raise ValueError('Unexpected leaf inventory')
    matrix = Counter()
    observed = Counter()
    for row in rows:
        labels = row['labels']
        if len(labels) != 5 or not all(x in STATES for x in labels):
            raise ValueError('Unexpected labels')
        observed.update(labels)
        matrix.update(combinations(labels, 2))
    pair_count = sum(matrix.values())
    same = sum(matrix[s, s] for s in STATES)
    binary_same = matrix['YES', 'YES'] + matrix['NO', 'NO']
    binary_total = sum(matrix[a, b] for a in ('YES', 'NO') for b in ('YES', 'NO'))
    if pair_count != 1780 or same != 1695:
        raise ValueError('Published agreement count did not reproduce')
    result = {'source_sha256': SOURCE_SHA, 'leaf_count': len(rows), 'runs': 5,
        'label_counts': {s: observed[s] for s in STATES},
        'matrix_lower_run_by_higher_run': {a: {b: matrix[a,b] for b in STATES} for a in STATES},
        'matching_pairs': {s: matrix[s,s] for s in STATES},
        'all_state_matching': {'numerator': same, 'denominator': pair_count},
        'both_binary_matching': {'numerator': binary_same, 'denominator': binary_total},
        'limitations': ['One story; ten run pairs per leaf share runs and are not independent observations.',
            'Both-binary agreement conditions on observed states and cannot measure accuracy or an intervention effect.',
            'Label agreement does not validate evidence, judge identity, or human alignment.']}
    print(json.dumps(result, sort_keys=True, indent=2))

if __name__ == '__main__':
    main()