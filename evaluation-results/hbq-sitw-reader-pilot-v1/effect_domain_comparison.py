"""Compare the saved effect domain on the exposed Stories in the Wild panel."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import runpy

FREEZE = 'd006098e1ce8faae6d04381f70e4fc203c48a6db88c4060f597226efd0e6453f'
REFERENCE = 'a244cf3157ed76f1cc48917d5c92af953ce79ef2774f2223b724248741f935dd'
PRIOR = '9fbf8b7937612a70a9e74d37c1684ad29b30f0d684c106ba7feef25e8cc4b343'
REPRODUCER = '87d1c33e72ec7797c76d110cca6b2cf611cd389967a9ba2e02c1cc39b1a37f78'
PROJECTOR = 'ec681885ad886d4ef1f968013bdb60cc937631ca92b5b00b128d2ccf5b3f6dc6'
BUNDLE = '6ee6d26974197f7ec0af8646376ff14c4df38001339de3d0e36afc8b48e6deda'
METHODS = ('cwr', 'effect', 'direct', 'words')


def checked(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('Changed input: ' + str(path))
    return raw


def direction(a, b):
    return (a > b) - (a < b)


def evaluate(cases, refs, axis):
    groups = defaultdict(list)
    for case in cases:
        groups[case['prompt_type']].append(case)
    counts = {key: Counter() for key in METHODS}
    per_group = []
    human_ties = missing = planned = 0
    for items in groups.values():
        local = {key: Fraction() for key in METHODS}
        n = 0
        for a, b in combinations(items, 2):
            planned += 1
            x, y = refs[a['story_id']][axis], refs[b['story_id']][axis]
            if x is None or y is None:
                missing += 1
                continue
            human = direction(x, y)
            if not human:
                human_ties += 1
                continue
            values = {'cwr': (a['cwr'], b['cwr']), 'effect': (a['effect'], b['effect']),
                      'direct': (a['direct'][axis] if a['direct'] else None,
                                 b['direct'][axis] if b['direct'] else None),
                      'words': (a['words'], b['words'])}
            if any(value is None for pair in values.values() for value in pair):
                missing += 1
                continue
            n += 1
            for key, (left, right) in values.items():
                found = direction(left, right)
                state = 'tie' if not found else 'correct' if found == human else 'opposite'
                counts[key][state] += 1
                local[key] += Fraction(1, 2) if state == 'tie' else int(state == 'correct')
        if n:
            per_group.append({key: value / n for key, value in local.items()})
    if not per_group:
        raise ValueError('No evaluable prompt groups')
    group_n = len(per_group)
    means = {key: sum((g[key] for g in per_group), Fraction()) / group_n for key in METHODS}
    intervals = {}
    for other in ('cwr', 'direct', 'words'):
        draws = sorted(sum((per_group[i]['effect'] - per_group[i][other] for i in sample), Fraction()) / group_n
                       for sample in product(range(group_n), repeat=group_n))
        intervals[other] = [float(draws[int(Fraction(25,1000)*(len(draws)-1))]),
                            float(draws[int(Fraction(975,1000)*(len(draws)-1))])]
    return {'planned_pairs': planned, 'strict_common_pairs': sum(counts['cwr'].values()),
            'reference_ties': human_ties, 'missing_pairs': missing, 'groups': group_n,
            'methods': {key: {'correct': counts[key]['correct'], 'tie': counts[key]['tie'],
                              'opposite': counts[key]['opposite'], 'equal_group_credit': float(means[key])}
                        for key in METHODS},
            'effect_minus': {key: float(means['effect'] - means[key]) for key in ('cwr','direct','words')},
            'effect_minus_group_bootstrap_95': intervals}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--study-root', type=Path, required=True)
    p.add_argument('--reproducer', type=Path, required=True)
    p.add_argument('--projector', type=Path, required=True)
    p.add_argument('--bundle', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    root = args.study_root.resolve(strict=True)
    freeze = json.loads(checked(root / 'rated-pilot-predictions-freeze-v1.json', FREEZE))
    prior = json.loads(checked(root / 'rated-pilot-analysis-v1.json', PRIOR))
    checked(args.reproducer, REPRODUCER)
    checked(args.projector, PROJECTOR)
    bundle = json.loads(checked(args.bundle, BUNDLE))
    original = runpy.run_path(str(args.reproducer))
    projector = runpy.run_path(str(args.projector))
    if (freeze['planned'] != 18 or len(freeze['cases']) != 18 or prior['freeze_sha256'] != FREEZE
        or prior['reference_sha256'] != REFERENCE):
        raise ValueError('Frozen panel differs')
    cases = freeze['cases']
    refs, _, _ = original['reference_rows'](checked(root / 'ratings-source-a244.csv', REFERENCE), cases)
    previous = original['compare'](cases, refs)
    if previous != prior['axes']:
        raise ValueError('Published baseline comparison differs')
    usable = 0
    for case in cases:
        case['effect'] = None
        if case['cwr'] is None:
            continue
        score = json.loads(checked(root / f"live-rated-pilot-v3/case-{case['ordinal']:03d}/cwr/score.json", case['score_sha256']))
        if Fraction(str(score['final_score']['observed'])) != Fraction(str(case['cwr'])):
            raise ValueError('Frozen full score differs')
        projected = projector['project'](score, bundle, 'prose.short_story')
        if projected['projection_fraction'] is None:
            raise ValueError('Effect projection unavailable')
        case['effect'] = Fraction(projected['projection_fraction'])
        usable += 1
    if usable != 17:
        raise ValueError('Unexpected common score count')
    results = {axis: evaluate(cases, refs, axis) for axis in original['AXES']}
    for axis, result in results.items():
        prior_axis = prior['axes'][axis]
        if result['groups'] != prior_axis['groups_with_evaluable_pairs']:
            raise ValueError('Prior group count differs')
        for key in ('cwr', 'direct', 'words'):
            if abs(result['methods'][key]['equal_group_credit'] - prior_axis['equal_group_mean_credit'][key]) > 1e-12:
                raise ValueError('Prior method credit differs')
    output = {'policy': 'sitw_effect_domain_development_v1', 'planned_cases':18, 'common_scored_cases':usable,
        'input_sha256': {'freeze': FREEZE, 'reference': REFERENCE, 'prior': PRIOR, 'reproducer': REPRODUCER,
                         'projector': PROJECTOR, 'compiled_reference_bundle': BUNDLE},
        'axes': results,
        'limits': 'Post-hoc selected development comparison using previously exposed references and saved full-rubric judgments. '
                  'Effect uses nominal points without overall penalties; a shorter or standalone prompt is not tested. '
                  'Prompt groups, stories and readers recur; group bootstrap conditions on this sample and fixed reader means. '
                  'Not independent confirmation or a promotion.'}
    raw = (json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as stream:
        stream.write(raw)
    print(json.dumps({'sha256': hashlib.sha256(raw).hexdigest(), 'axes': results}, sort_keys=True))


if __name__ == '__main__':
    main()
