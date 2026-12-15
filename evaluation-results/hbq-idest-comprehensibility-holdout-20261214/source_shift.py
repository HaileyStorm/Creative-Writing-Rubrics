"""Post-hoc source-specific shift fitted on 35 earlier IDEST stories."""
import argparse
from collections import defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random

TRAIN_P = 'b1d47dcbce4355b6261be8228e63bb32d7ffc32bfe8a887bba24adc92349f057'
TRAIN_R = '4ebfd4787696ea4f22266393c52411aca5a7adb512301f7e76312c74fb8f68e2'
TEST_P = 'ccfdf613686ee33362f3212be55dae6318aa4b892b927ee24937326ab6158510'
TEST_R = 'bc32c14fbd71ee5f9ebb3eb80633a3a585d5ad6496ce860516f13cf13f84af8d'
SEED, DRAWS = 20261215, 5000


def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('input hash differs: ' + path.name)
    return json.loads(raw)


def cohort(root, pred_name, pred_hash, ref_name, ref_hash, expected):
    frozen = read(root / pred_name, pred_hash)
    refs = read(root / ref_name, ref_hash)
    if refs['freeze_sha256'] != pred_hash:
        raise ValueError('freeze/reference binding differs')
    preds = {r['ordinal']: r for r in frozen['cases']}
    if len(preds) != len(frozen['cases']):
        raise ValueError('duplicate prediction')
    groups, seen, story_hashes = defaultdict(list), set(), set()
    for ref in refs['cases']:
        n = ref['ordinal']
        if n in seen:
            raise ValueError('duplicate reference')
        seen.add(n)
        pred = preds[n]
        if pred['state'] != 'completed' or pred['story_sha256'] != ref['story_sha256']:
            raise ValueError('case identity differs')
        story_hashes.add(pred['story_sha256'])
        row = {'target': float((Fraction(str(ref['reader_mean'])) - 1) / 8),
               'projection': float(Fraction(pred['confidence_projection'])),
               'direct': float((Fraction(pred['direct']) - 1) / 8)}
        if any(not 0 <= v <= 1 for v in row.values()):
            raise ValueError('mapped scale outside 0–1')
        groups[ref['language']].append(row)
    if len(seen) != expected or len(story_hashes) != expected or len(groups) != 6:
        raise ValueError('case inventory differs')
    return dict(groups), story_hashes


def equal_language(groups, function):
    return sum(sum(function(row) for row in rows) / len(rows) for rows in groups.values()) / len(groups)


def fit(groups):
    correction = equal_language(groups, lambda r: r['target'] - r['projection'])
    constant = equal_language(groups, lambda r: r['target'])
    return correction, constant


def clipped(x):
    return min(1.0, max(0.0, x))


def errors(groups, correction, constant):
    predictors = {'projection': lambda r: r['projection'],
                  'shifted': lambda r: clipped(r['projection'] + correction),
                  'direct': lambda r: r['direct'], 'constant': lambda r: constant}
    return {m: equal_language(groups, lambda r: abs(predict(r) - r['target']))
            for m, predict in predictors.items()}


def run(train_root, test_root):
    train, train_hashes = cohort(train_root, 'predictions-merged-v2.private.json', TRAIN_P,
                                 'selected-reference-merged-v2.private.json', TRAIN_R, 35)
    test, test_hashes = cohort(test_root, 'predictions-holdout-combined-v1.private.json', TEST_P,
                               'selected-reference-holdout-combined-v1.private.json', TEST_R, 70)
    if train_hashes & test_hashes or set(train) != set(test):
        raise ValueError('cohorts overlap or languages differ')
    correction, constant = fit(train)
    train_error, test_error = errors(train, correction, constant), errors(test, correction, constant)
    per_language = {k: errors({k: rows}, correction, constant) for k, rows in sorted(test.items())}
    clipped_cases = sum(not 0 <= r['projection'] + correction <= 1
                        for rows in test.values() for r in rows)
    # Within-language strict-pair ordering, counting ties created by clipping.
    changed_pairs = sum(((a['projection'] > b['projection']) - (a['projection'] < b['projection'])) !=
                        ((clipped(a['projection'] + correction) > clipped(b['projection'] + correction)) -
                         (clipped(a['projection'] + correction) < clipped(b['projection'] + correction)))
                        for rows in test.values() for a, b in combinations(rows, 2))
    rng = random.Random(SEED)
    draws = {'shifted_minus_direct': [], 'shifted_minus_constant': [], 'shifted_minus_projection': []}
    for _ in range(DRAWS):
        sampled_train = {k: [rows[rng.randrange(len(rows))] for _ in rows]
                         for k, rows in sorted(train.items())}
        sampled_test = {k: [rows[rng.randrange(len(rows))] for _ in rows]
                        for k, rows in sorted(test.items())}
        c, base = fit(sampled_train)
        trial = errors(sampled_test, c, base)
        for control in ('direct', 'constant', 'projection'):
            draws['shifted_minus_' + control].append(trial['shifted'] - trial[control])
    def interval(values):
        values.sort()
        return [values[(len(values)-1)*n//1000] for n in (25, 975)]
    return {'training_cases': 35, 'later_cases': 70, 'training_correction': correction,
            'training_reference_constant': constant, 'training_mae': train_error,
            'later_mae': test_error, 'later_mae_per_language': per_language,
            'clipped_later_cases': clipped_cases, 'changed_within_language_pairs': changed_pairs,
            'bootstrap': {'seed': SEED, 'draws': DRAWS, 'intervals': {k: interval(v) for k, v in draws.items()}},
            'limitations': ['Post-hoc, same-source analysis; later outcomes were already open when designed.',
                            'Correction and constant fitted on earlier reader means; no judge model trained.',
                            'Scale mapping assumes comparable 0–1 endpoints and intervals.',
                            'Story bootstrap refits the shift but not reader, source or selection uncertainty.',
                            'Shared raters or source effects may span both cohorts; not independent validation.']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--training-root', required=True, type=Path)
    parser.add_argument('--holdout-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    data = run(args.training_root, args.holdout_root)
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
