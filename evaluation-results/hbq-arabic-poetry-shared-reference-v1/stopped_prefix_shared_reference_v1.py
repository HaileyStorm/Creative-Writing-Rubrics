"""Compare saved methods on the same reader-concordant development pairs."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import io
import itertools
import json
import math
from pathlib import Path

PLAN = '093a9d99febbdf334b7c6c9e06866458dd2d195eb7006a3483cd54cb17a3f9c1'
HELD = '6e7231b371d64b627fc05bbd0339f24a7567f122c24d4b6d7ffee92501446bf3'
PRIOR = 'b030dce5436f1bb5a9bbca6ae005b28525fe5714b6ca526d5a94ae1df8513d48'
RATERS = {'A': 'dcfb76a682fcb3d7d706c2f2416efe7f516b7cf011bc5d7551f120129c7a29a5',
          'B': 'c62e2a0271ac23fcd31489cc48e2928372e58db761a14218064e16b5b242bdae'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected):
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError('Input changed: ' + path.name)
    return raw


def numeric(value, low=None, high=None):
    if isinstance(value, bool):
        raise ValueError('Boolean score')
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(x):
        return None
    if (low is not None and x < low) or (high is not None and x > high):
        raise ValueError('Score outside scale')
    return x


def compare(a, b):
    return (a > b) - (a < b)


def category(prediction, reference):
    return 'tie' if prediction == 0 else 'match' if prediction == reference else 'opposite'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    plan = json.loads(read(root/'pilot-v2'/'plan.json', PLAN))
    held = json.loads(read(root/'live-pilot-v3'/'held.json', HELD))
    prior = json.loads(read(root/'stopped-prefix-reader-agreement-v1.json', PRIOR))
    if held['completed'] != 10 or prior['scope']['completed_cases'] != 10:
        raise ValueError('Stopped prefix differs')
    cases = []
    for row in plan['cases']:
        directory = root/'live-pilot-v3'/row['case']
        if not (directory/'completed.json').is_file():
            continue
        done = json.loads((directory/'completed.json').read_bytes())
        if done['case'] != row['case'] or done['cwr_verdicts'] != 95:
            raise ValueError('Completed case differs')
        score = json.loads(read(directory/'cwr'/'score.json', done['cwr_score_sha256']))
        read(directory/'cwr'/'verdicts.jsonl', done['cwr_verdicts_sha256'])
        admission = json.loads(read(directory/'aa'/'admission.json', done['aa_admission_sha256']))
        response = read(directory/'aa'/'response.original.json', done['response_sha256'])
        if (score['status'] != 'SCORED' or score['hard_gate_status'] != 'VALID' or
                done['cwr_status'] != 'SCORED' or done['aa_status'] != 'SCORED' or
                admission['assessment_status'] != 'SCORED' or admission['raw_response_sha256'] != sha(response)):
            raise ValueError('Completed score status or binding differs')
        cwr = numeric(score['final_score']['observed'], 0, 100)
        direct = numeric(admission['response']['result']['score'], 1, 7)
        if cwr is None or direct is None:
            raise ValueError('Missing score')
        cases.append({'key': (str(row['source_id']), row['source_system']), 'group': row['prompt_group'],
                      'cwr': cwr, 'direct': direct})
    keys = {x['key'] for x in cases}
    if len(cases) != 10 or len(keys) != 10 or sorted(Counter(x['group'] for x in cases).values()) != [5, 5]:
        raise ValueError('Unexpected completed cases')
    raters = {}
    for name, expected in RATERS.items():
        raw = read(root/'source'/'human_ratings'/f'rater_{name}.csv', expected)
        rows = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''))
        values = {}
        for row in rows:
            key = (str(row['prompt']), row['system'])
            if key not in keys:
                continue
            if key in values:
                raise ValueError('Duplicate rater row')
            values[key] = {axis: numeric(row[axis]) for axis in ('overall', 'quality')}
        if set(values) != keys:
            raise ValueError('Rater membership differs')
        raters[name] = values
    axes = {}
    for axis in ('overall', 'quality'):
        reference, matrix = Counter(), Counter()
        group_totals = defaultdict(Counter)
        for left, right in itertools.combinations(cases, 2):
            if left['group'] != right['group']:
                continue
            a1, a2 = (raters['A'][x['key']][axis] for x in (left, right))
            b1, b2 = (raters['B'][x['key']][axis] for x in (left, right))
            if None in (a1, a2, b1, b2):
                reference['missing'] += 1
                continue
            a, b = compare(a1, a2), compare(b1, b2)
            if a == b == 0:
                reference['both_tied'] += 1
            elif a == 0:
                reference['a_tied_b_strict'] += 1
            elif b == 0:
                reference['b_tied_a_strict'] += 1
            elif a != b:
                reference['both_strict_opposite_direction'] += 1
            else:
                reference['both_strict_same_direction'] += 1
                cwr = category(compare(left['cwr'], right['cwr']), a)
                direct = category(compare(left['direct'], right['direct']), a)
                matrix[f'{cwr}/{direct}'] += 1
                group_totals[left['group']][f'{cwr}/{direct}'] += 1
        if sum(reference.values()) != 20 or dict(reference) != prior['axes'][axis]['counts']:
            raise ValueError('Prior reader agreement does not reproduce')
        n = reference['both_strict_same_direction']
        if sum(matrix.values()) != n:
            raise ValueError('Paired matrix denominator differs')
        credit = {}
        for method, index in (('cwr', 0), ('direct', 1)):
            credits = sum((Fraction(1) if key.split('/')[index] == 'match' else
                           Fraction(1, 2) if key.split('/')[index] == 'tie' else Fraction()) * count
                          for key, count in matrix.items())
            credit[method] = float(credits/n) if n else None
        axes[axis] = {'reader_concordant_strict_pairs': n, 'reference_dispositions': dict(reference),
                      'paired_method_outcomes': dict(matrix), 'pooled_pair_credit': credit,
                      'prompt_groups_with_pairs': len(group_totals)}
    result = {'policy': 'arabic_poetry_stopped_prefix_shared_reference_v1',
              'scope': {'completed_cases': 10, 'completed_prompt_groups': 2,
                        'planned_within_prompt_pairs': 50, 'incomplete_case_pairs': 30},
              'inputs': {'plan_sha256': PLAN, 'held_sha256': HELD, 'reader_agreement_sha256': PRIOR,
                         'rater_files_sha256': RATERS}, 'axes': axes,
              'limitations': ['Post-hoc restriction to both readers strict and concordant; tie and conflict cases are excluded.',
                              'Derived numeric-rating orders are not direct pairwise ballots; reader identities are not independently authenticated.',
                              'Prompt groups, systems, poems and reader ratings are dependent; stopped prefix is nonrandom and incomplete.',
                              'This is not an independent human ceiling, causal comparison, population estimate or candidate promotion.',
                              'CSV and saved outputs are decoded locally; no individual text, score or rating is emitted.']}
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as stream:
        stream.write(raw)
    print(json.dumps({'sha256': sha(raw), 'scope': result['scope'], 'axes': axes}, sort_keys=True))


if __name__ == '__main__':
    main()
