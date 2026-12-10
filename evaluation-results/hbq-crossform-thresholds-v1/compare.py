"""Reproduce the two saved cohort aggregates without opening individual records."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def read(path, expected):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Source aggregate hash differs')
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fiction', required=True)
    parser.add_argument('--poetry', required=True)
    args = parser.parse_args()
    fiction = read(args.fiction, 'ab2df8363ee119adf71d39421996bd3c582d9ab7ed7ae760992af37d938dcd7b')
    poetry = read(args.poetry, '685836e74091ec0e618dd0af9154718b3a26b59d068f89561d53e0ae827af94a')
    ids = fiction['question_ids_in_order']
    if len(ids) != 4 or fiction['cases'] != 51 or poetry['aggregate']['cases'] != 11:
        raise ValueError('Cohort or question inventory differs')
    if poetry['aggregate']['effective_state_changes'] != 0:
        raise ValueError('Poetry raw/effective states differ')
    fiction_counts = [Counter() for _ in ids]
    for pattern, count in fiction['patterns'].items():
        states = pattern.split('/')
        if len(states) != 4 or type(count) is not int or count < 0:
            raise ValueError('Invalid fiction pattern')
        for state, counter in zip(states, fiction_counts):
            if state not in ('YES', 'NO', 'NOT_APPLICABLE', 'CANNOT_ASSESS'):
                raise ValueError('Invalid fiction state')
            counter[state] += count
    rows = []
    for qid, f in zip(ids, fiction_counts):
        p = poetry['aggregate']['criterion_state_frequencies'][qid]
        if sum(f.values()) != 51 or sum(p.values()) != 11:
            raise ValueError('Threshold denominator differs')
        rows.append({'question_id': qid, 'fiction_states': dict(f), 'poetry_states': p})
    print(json.dumps({'selected_cases': {'fiction': 51, 'poetry': 11}, 'thresholds': rows},
                     sort_keys=True, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
