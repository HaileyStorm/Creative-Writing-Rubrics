"""Count existing reader-order agreement on the stopped ten-case pilot prefix."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import itertools
import json
import math
from pathlib import Path

PLAN = '093a9d99febbdf334b7c6c9e06866458dd2d195eb7006a3483cd54cb17a3f9c1'
HELD = '6e7231b371d64b627fc05bbd0339f24a7567f122c24d4b6d7ffee92501446bf3'
PRIOR = '54ad8f69899620ea51621a70a2bffb873177a6c1779ad718690912b128c20d8c'
RATERS = {'A': 'dcfb76a682fcb3d7d706c2f2416efe7f516b7cf011bc5d7551f120129c7a29a5',
          'B': 'c62e2a0271ac23fcd31489cc48e2928372e58db761a14218064e16b5b242bdae'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected):
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError('Source bytes differ: ' + path.name)
    return raw


def number(value):
    try:
        n = float(value)
    except (ValueError, TypeError):
        return None
    return n if math.isfinite(n) else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    plan = json.loads(read(root/'pilot-v2'/'plan.json', PLAN))
    held = json.loads(read(root/'live-pilot-v3'/'held.json', HELD))
    prior = json.loads(read(root/'pilot-analysis-v6.json', PRIOR))
    if held['completed'] != 10 or prior['completed_cases'] != 10 or prior['end_record_sha256'] != HELD:
        raise ValueError('Held prefix differs')
    selected = []
    for row in plan['cases']:
        directory = root/'live-pilot-v3'/row['case']
        if not (directory/'completed.json').is_file():
            continue
        done = json.loads((directory/'completed.json').read_bytes())
        if done['case'] != row['case'] or done['cwr_verdicts'] != 95:
            raise ValueError('Completed record differs')
        read(directory/'cwr'/'score.json', done['cwr_score_sha256'])
        read(directory/'cwr'/'verdicts.jsonl', done['cwr_verdicts_sha256'])
        read(directory/'aa'/'admission.json', done['aa_admission_sha256'])
        selected.append({'key': (str(row['source_id']), row['source_system']), 'group': row['prompt_group']})
    keys = {item['key'] for item in selected}
    if len(selected) != 10 or len(keys) != 10 or sorted(Counter(x['group'] for x in selected).values()) != [5, 5]:
        raise ValueError('Unexpected completed membership')
    by_rater = {}
    for name, pin in RATERS.items():
        raw = read(root/'source'/'human_ratings'/f'rater_{name}.csv', pin)
        reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''))
        values = {}
        for row in reader:
            key = (str(row['prompt']), row['system'])
            if key not in keys:
                continue
            if key in values:
                raise ValueError('Duplicate selected rating identity')
            values[key] = {axis: number(row[axis]) for axis in ('overall', 'quality')}
        if set(values) != keys:
            raise ValueError('Missing selected rating identity')
        by_rater[name] = values
    results = {}
    for axis in ('overall', 'quality'):
        counts = Counter()
        for left, right in itertools.combinations(selected, 2):
            if left['group'] != right['group']:
                continue
            a1, a2 = (by_rater['A'][item['key']][axis] for item in (left, right))
            b1, b2 = (by_rater['B'][item['key']][axis] for item in (left, right))
            if None in (a1, a2, b1, b2):
                counts['missing'] += 1
                continue
            da, db = (a1 > a2) - (a1 < a2), (b1 > b2) - (b1 < b2)
            if da == db == 0:
                counts['both_tied'] += 1
            elif da == 0:
                counts['a_tied_b_strict'] += 1
            elif db == 0:
                counts['b_tied_a_strict'] += 1
            elif da == db:
                counts['both_strict_same_direction'] += 1
            else:
                counts['both_strict_opposite_direction'] += 1
        if sum(counts.values()) != 20:
            raise ValueError('Within-prompt pair denominator differs')
        a_strict = counts['b_tied_a_strict'] + counts['both_strict_same_direction'] + counts['both_strict_opposite_direction']
        b_strict = counts['a_tied_b_strict'] + counts['both_strict_same_direction'] + counts['both_strict_opposite_direction']
        for name, actual in (('A', a_strict), ('B', b_strict)):
            if prior['matched_comparisons'][f'{name}_{axis}']['pair_status']['strict_reference'] != actual:
                raise ValueError('Previously published reference denominator differs')
        denominator = counts['both_strict_same_direction'] + counts['both_strict_opposite_direction']
        results[axis] = {'completed_within_prompt_pairs': 20, 'counts': dict(counts),
                         'same_direction_given_both_strict': counts['both_strict_same_direction']/denominator if denominator else None}
    result = {'policy': 'arabic_poetry_stopped_prefix_reader_agreement_v1',
              'inputs': {'plan_sha256': PLAN, 'held_sha256': HELD, 'prior_analysis_sha256': PRIOR, 'rater_files_sha256': RATERS},
              'scope': {'planned_cases': 25, 'completed_cases': 10, 'completed_prompt_groups': 2,
                        'planned_within_prompt_pairs': 50, 'incomplete_case_pairs': 30, 'source_reader_labels': 2},
              'axes': results,
              'limitations': ['Source IDs do not independently authenticate separate people or their viewing conditions.',
                              'Numeric ratings are treated as within-prompt ordinal comparisons, not direct pairwise ballots.',
                              'The stopped prefix, cases and pairs are dependent and nonrandom; this is not a population estimate or universal human ceiling.',
                              'CSV rows are decoded locally; only aggregate counts are emitted. No new labels or provider calls.']}
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as stream:
        stream.write(raw)
    print(json.dumps({'sha256': sha(raw), 'scope': result['scope'], 'axes': results}, sort_keys=True))


if __name__ == '__main__':
    main()
