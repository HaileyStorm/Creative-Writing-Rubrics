"""Recount effect-domain pair directions without the projection helper."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import runpy


def load(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Changed source: ' + str(path))
    return raw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--study-root', type=Path, required=True)
    parser.add_argument('--reproducer', type=Path, required=True)
    parser.add_argument('--aggregate', type=Path, required=True)
    args = parser.parse_args()
    root = args.study_root
    freeze = json.loads(load(root/'rated-pilot-predictions-freeze-v1.json',
        'd006098e1ce8faae6d04381f70e4fc203c48a6db88c4060f597226efd0e6453f'))
    load(args.reproducer, '87d1c33e72ec7797c76d110cca6b2cf611cd389967a9ba2e02c1cc39b1a37f78')
    original = runpy.run_path(str(args.reproducer))
    refs = original['reference_rows'](load(root/'ratings-source-a244.csv',
        'a244cf3157ed76f1cc48917d5c92af953ce79ef2774f2223b724248741f935dd'), freeze['cases'])[0]
    groups = defaultdict(list)
    for case in freeze['cases']:
        if case['cwr'] is None:
            continue
        score = json.loads(load(root/f"live-rated-pilot-v3/case-{case['ordinal']:03d}/cwr/score.json", case['score_sha256']))
        domains = [d for d in score['domains'] if d['domain_id'] == 'effect']
        if len(domains) != 1 or domains[0]['nominal_points'] != 10:
            raise ValueError('Effect domain differs')
        score = Fraction(str(domains[0]['score']['observed'])) / 10
        groups[case['prompt_type']].append((case['story_id'], score, case['cwr'], case['direct'], case['words']))
    found = {}
    for axis in original['AXES']:
        counts = Counter()
        group_credit = []
        for stories in groups.values():
            half_points = n = 0
            for i, one in enumerate(stories):
                for two in stories[i+1:]:
                    a, b = refs[one[0]][axis], refs[two[0]][axis]
                    if a is None or b is None or a == b or one[3] is None or two[3] is None:
                        continue
                    n += 1
                    delta = one[1] - two[1]
                    state = 'tie' if delta == 0 else 'correct' if (delta > 0) == (a > b) else 'opposite'
                    counts[state] += 1
                    half_points += 1 if state == 'tie' else 2 if state == 'correct' else 0
            if n:
                group_credit.append(Fraction(half_points, 2*n))
        found[axis] = {'correct': counts['correct'], 'tie': counts['tie'], 'opposite': counts['opposite'],
                       'equal_group_credit': float(sum(group_credit, Fraction()) / len(group_credit))}
    aggregate = json.loads(args.aggregate.read_bytes())['axes']
    for axis, item in found.items():
        expected = aggregate[axis]['methods']['effect']
        if any(item[k] != expected[k] for k in ('correct', 'tie', 'opposite')) or abs(item['equal_group_credit'] - expected['equal_group_credit']) > 1e-12:
            raise ValueError('Effect recount differs: ' + axis)
    print(json.dumps(found, sort_keys=True))


if __name__ == '__main__':
    main()
