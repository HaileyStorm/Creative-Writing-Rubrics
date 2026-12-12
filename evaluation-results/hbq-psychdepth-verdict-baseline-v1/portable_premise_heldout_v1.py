"""Compare saved-state modes with a whole story premise held out.

This is a descriptive baseline for model outputs, not a human quality label.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path


def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Source hash changed: ' + path.name)
    return json.loads(raw)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint-index', type=Path, required=True)
    parser.add_argument('--queue', type=Path, required=True)
    parser.add_argument('--score-root', type=Path, required=True)
    args = parser.parse_args()
    index_hash = '5668b494a0bd0d7b5b89d0273ba54bf134430181740401c6cf39d557082a4d62'
    queue_hash = '01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736'
    index = read(args.checkpoint_index, index_hash)
    queue = read(args.queue, queue_hash)
    cases = {r['case']: r for r in index['cases']}
    entries = {r['ordinal']: r for r in queue['entries']}
    if len(cases) != 51 or not set(cases).issubset(entries):
        raise ValueError('Unexpected saved case membership')
    labels, groups, total = {}, defaultdict(list), Counter()
    for n, case in sorted(cases.items()):
        score = read(args.score_root / f'case-{n:03d}/cwr-run/score.json', case['score_sha256'])
        questions = [q for section in ('domains', 'penalties') for group in score[section] for q in group['questions']]
        questions += [q for section in ('hard_gates', 'supplemental') for q in score[section]]
        labels[n] = {q['question_id']: q['verdict'] for q in questions}
        if len(labels[n]) != case['criterion_count'] or len(labels[n]) != len(questions):
            raise ValueError('Criterion count differs')
        total.update(labels[n].values())
        groups[entries[n]['premise_id']].append(n)
    if len(groups) != 10 or dict(total) != index['criterion_state_counts']:
        raise ValueError('Group or recorded-state totals differ')
    expected = set(next(iter(labels.values())))
    if len(expected) != 178 or any(set(v) != expected for v in labels.values()):
        raise ValueError('Criterion membership differs')
    all_counts = {q: Counter(labels[n][q] for n in cases) for q in expected}
    combined, per_group = Counter(), []
    for held in groups.values():
        counts = Counter()
        for n in held:
            for q, truth in labels[n].items():
                train = all_counts[q] - Counter(labels[h][q] for h in held)
                top = max(train.values())
                winners = [state for state, count in train.items() if count == top]
                if len(winners) != 1:
                    counts['abstained'] += 1
                else:
                    counts['correct' if winners[0] == truth else 'incorrect'] += 1
        counts['positions'] = len(held) * len(expected)
        if counts['correct'] + counts['incorrect'] + counts['abstained'] != counts['positions']:
            raise ValueError('Position totals do not reconcile')
        combined.update(counts)
        per_group.append(counts['correct'] / counts['positions'])
    out = {'policy': 'psychdepth_premise_heldout_modal_recorded_state_v1',
           'sources': {'checkpoint_index_sha256': index_hash, 'queue_sha256': queue_hash},
           'cases': len(cases), 'groups': len(groups), 'criteria': len(expected), **dict(combined),
           'pooled_correct_fraction_all': combined['correct'] / combined['positions'],
           'equal_group_correct_fraction_all': sum(per_group) / len(per_group),
           'group_correct_fraction_range': [min(per_group), max(per_group)],
           'limitations': ['Predicts recorded model states, not human truth, new model performance or repeatability.',
                           'Groups share readers and prior exposure; they are not independent confirmation.',
                           'Training counts weight cases equally, not premises; ties abstain.',
                           'Same criterion IDs do not authenticate equal context, provider or model.']}
    raw = (json.dumps(out, sort_keys=True, indent=2) + '\n').encode()
    import sys
    sys.stdout.buffer.write(raw)

if __name__ == '__main__':
    main()
