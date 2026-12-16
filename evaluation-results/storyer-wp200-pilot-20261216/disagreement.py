"""Aggregate matched prediction disagreements in the exposed StoryER pilot."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent


def checked(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError('Changed input: ' + path.name)
    return data

def sign(value):
    return (value > 0) - (value < 0)

def credit(prediction, reference):
    return Fraction(1, 2) if prediction == 0 else Fraction(int(prediction == reference))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study-dir', type=Path, required=True)
    parser.add_argument('--source-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    study, source = args.study_dir, args.source_dir
    freeze = json.loads(checked(study/'predictions.private.json', 'f4a9cfe0d6dbc754cbf91b3966be444bc995381bc985da6d6850756f318a8941'))
    primary = json.loads(checked(study/'analysis-v2.json', '8034f5abd7c6ea8ddba41dd5c7e3a92e6e91efdae36402aca0617dea792a3ae0'))
    checked(HERE/'extract_reference_v2.py', '559b51efab3dc08b4744cabd6c5260a2774b3bd1626c0abbb253386575854a92')
    reader = runpy.run_path(str(HERE/'extract_reference_v2.py'))
    selected = [{'ordinal': x['ordinal'], 'source_sha256': x['source_sha256']} for x in freeze['cases']]
    refs = {x['ordinal']: x['reference_mean'] for x in reader['extract']((source/'story_correlation.pinned.pkl').read_bytes(), selected)}
    rows = [{name: Fraction(str(case[name])) for name in ('cwr','direct','words')} | {'ref': Fraction(str(refs[case['ordinal']]))}
            for case in freeze['cases'] if case['state'] == 'completed']
    if len(rows) != 11 or primary['aggregate']['shared_strict_reference_pairs'] != 47:
        raise ValueError('Unexpected source membership')
    counts = {name: Counter() for name in ('cwr_vs_words','cwr_vs_direct','direct_vs_words')}
    earned = Counter()
    reference_ties = 0
    for a, b in combinations(rows, 2):
        ref = sign(a['ref'] - b['ref'])
        if not ref:
            reference_ties += 1
            continue
        predicted = {name: sign(a[name] - b[name]) for name in ('cwr','direct','words')}
        for name, pred in predicted.items():
            earned[name] += credit(pred, ref)
        for left, right in (('cwr','words'),('cwr','direct'),('direct','words')):
            c = counts[left+'_vs_'+right]
            x, y = predicted[left], predicted[right]
            if x and y and x != y:
                c['strict_disagreements'] += 1
                c['left_correct'] += int(x == ref)
                c['right_correct'] += int(y == ref)
            elif x == y:
                c['same_prediction'] += 1
            elif not x:
                c['left_ties_right_strict'] += 1
                c['right_correct_when_left_ties'] += int(y == ref)
            else:
                c['right_ties_left_strict'] += 1
                c['left_correct_when_right_ties'] += int(x == ref)
    if reference_ties != 8 or earned != {'cwr': Fraction(29), 'direct': Fraction(35), 'words': Fraction(32)}:
        raise ValueError('Independent pair recount differs')
    result = {'policy': 'storyer_matched_disagreements_v2', 'completed_stories': 11,
              'planned_stories': 12, 'reference_tied_pairs': reference_ties, 'strict_reference_pairs': 47,
              'predicted_pair_credits': {k: str(v) for k,v in earned.items()},
              'comparisons': {name: {key: c[key] for key in ('strict_disagreements','left_correct','right_correct',
                                'same_prediction','left_ties_right_strict','right_ties_left_strict',
                                'right_correct_when_left_ties','left_correct_when_right_ties')}
                              for name,c in counts.items()},
              'limitations': 'Post-hoc conditional pair subsets on selected, already exposed stories and author-file reference values; pairs share stories and are dependent. Not a causal mechanism, independent confirmation, or evidence that any rule generalizes. Case 32 remains held.'}
    for row in result['comparisons'].values():
        if (row['left_correct'] + row['right_correct'] != row['strict_disagreements'] or
            sum(row[k] for k in ('strict_disagreements','same_prediction','left_ties_right_strict','right_ties_left_strict')) != 47):
            raise AssertionError('Pair partition differs')
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
    with args.output.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    print(json.dumps({'sha256': sha256(raw).hexdigest(), **result}))

if __name__ == '__main__': main()
