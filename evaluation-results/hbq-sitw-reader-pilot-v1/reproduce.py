"""Compare frozen predictions with the pinned Stories in the Wild ratings.

Run only after the original process has stopped and the predictions are frozen.
The caller supplies the exact freeze hash and the pinned reference-file bytes.
Only aggregate results are emitted; source stories, ratings and identities stay local.
"""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import io
import itertools
import json
import os
from pathlib import Path

ROOT = None
REFERENCE_SHA = 'a244cf3157ed76f1cc48917d5c92af953ce79ef2774f2223b724248741f935dd'
PLAN_SHA = '1393c77fd58e0be0634f2f29b2e3a5d14c72d52715dcde009b5545bbe2edf030'
SELECTION_SHA = 'cca7804ee1f37a30e5c16b7f9b6cc022e32222c43ab3018f62a2b81f6aebd12a'
AXES = {'liking': 'like', 'coherence': 'coherent', 'creativity': 'creative',
        'grammaticality': 'grammatical'}
METHODS = ('cwr', 'direct', 'words')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def bad_constant(_):
    raise ValueError('Nonfinite JSON')


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_constant=bad_constant)


def checked(path, expected):
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError('Changed input: ' + path.name)
    return raw


def reference_rows(raw, cases):
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''))
    required = {'AssignmentId', 'RaterId', 'story_id', 'story', 'story_data_type',
                'story_writing_setup', *AXES.values()}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError('Reference columns differ')
    wanted = {case['story_id']: case for case in cases}
    if len(wanted) != len(cases):
        raise ValueError('Duplicate selected story')
    rows = defaultdict(list)
    for row in reader:
        if row['story_id'] in wanted:
            rows[row['story_id']].append(row)
    result, invalid = {}, Counter()
    agreement = {axis: Counter() for axis in AXES}
    for story_id, case in wanted.items():
        hits = rows[story_id]
        assignments = [r['AssignmentId'] for r in hits]
        raters = [r['RaterId'] for r in hits]
        if (len(hits) != case['source_rating_rows'] or len(hits) < 2 or
                not all(assignments) or not all(raters) or
                len(set(assignments)) != len(hits) or len(set(raters)) != len(hits)):
            raise ValueError('Selected source row identity differs')
        for row in hits:
            if (sha(row['story'].encode('utf-8')) != case['story_sha256'] or
                    row['story_data_type'] != case['prompt_type'] or
                    row['story_writing_setup'] != case['writing_setup']):
                raise ValueError('Selected source text or scope differs')
        means = {}
        for axis, field in AXES.items():
            values = []
            for row in hits:
                text = row[field].strip()
                if text in ('1', '2', '3', '4', '5', '6', '7'):
                    values.append(int(text))
                else:
                    invalid[axis] += 1
            means[axis] = Fraction(sum(values), len(values)) if len(values) == len(hits) else None
            if len(values) != len(hits):
                agreement[axis]['incomplete'] += 1
            elif len(set(values)) == 1:
                agreement[axis]['same_rating'] += 1
            else:
                agreement[axis]['different_ratings'] += 1
        result[story_id] = means
    return result, invalid, {axis: dict(counts) for axis, counts in agreement.items()}


def compare(cases, references, *, candidate=False):
    methods = METHODS + (('candidate',) if candidate else ())
    groups = defaultdict(list)
    for case in cases:
        groups[case['prompt_type']].append(case)
    result = {}
    for axis in AXES:
        by_group = {}
        for group, items in sorted(groups.items()):
            counts = Counter()
            credit = {method: Fraction() for method in methods}
            for left, right in itertools.combinations(items, 2):
                counts['planned'] += 1
                a, b = references[left['story_id']][axis], references[right['story_id']][axis]
                if a is None or b is None:
                    counts['missing_reference'] += 1
                    continue
                if a == b:
                    counts['reference_tie'] += 1
                    continue
                values = {
                    'cwr': (left['cwr'], right['cwr']),
                    'direct': (None if left['direct'] is None else left['direct'][axis],
                               None if right['direct'] is None else right['direct'][axis]),
                    'words': (left['words'], right['words']),
                }
                if candidate:
                    values['candidate'] = (left['candidate'], right['candidate'])
                if any(x is None for pair in values.values() for x in pair):
                    counts['missing_prediction'] += 1
                    continue
                counts['common_evaluable'] += 1
                ref_direction = 1 if a > b else -1
                for method, (x, y) in values.items():
                    direction = (x > y) - (x < y)
                    if direction == 0:
                        counts[method + '_ties'] += 1
                        credit[method] += Fraction(1, 2)
                    elif direction == ref_direction:
                        counts[method + '_matches'] += 1
                        credit[method] += 1
                    else:
                        counts[method + '_opposes'] += 1
            eligible = counts['common_evaluable']
            by_group[group] = {
                'planned_pairs': counts['planned'], 'missing_reference_pairs': counts['missing_reference'],
                'reference_ties': counts['reference_tie'], 'missing_prediction_pairs': counts['missing_prediction'],
                'common_evaluable_pairs': eligible,
                'methods': {method: {'matches': counts[method + '_matches'], 'ties': counts[method + '_ties'],
                                     'opposes': counts[method + '_opposes'],
                                     'pair_credit': float(credit[method] / eligible) if eligible else None}
                            for method in methods}}
        eligible_groups = [group for group in by_group.values() if group['common_evaluable_pairs']]
        result[axis] = {'groups': by_group, 'groups_with_evaluable_pairs': len(eligible_groups),
                        'equal_group_mean_credit': {
                            method: (sum(group['methods'][method]['pair_credit'] for group in eligible_groups) /
                                     len(eligible_groups) if eligible_groups else None)
                            for method in methods}}
    return result


def main():
    global ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study-root', type=Path, required=True)
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--candidate-freeze-sha256')
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    ROOT = args.study_root.resolve(strict=True)
    freeze = decode(checked(ROOT / 'rated-pilot-predictions-freeze-v1.json', args.freeze_sha256))
    if (freeze['policy'] != 'sitw_rated_prediction_freeze_v1' or freeze['plan_sha256'] != PLAN_SHA or
            freeze['selection_sha256'] != SELECTION_SHA or len(freeze['cases']) != 18):
        raise ValueError('Prediction freeze differs')
    candidate = None
    if args.candidate_freeze_sha256:
        candidate = decode(checked(ROOT / 'rated-pilot-candidate-freeze-v1.json', args.candidate_freeze_sha256))
        if (candidate['policy'] != 'sitw_ladder_candidate_freeze_v1' or
                candidate['original_freeze_sha256'] != args.freeze_sha256 or
                candidate['plan_sha256'] != PLAN_SHA):
            raise ValueError('Candidate freeze differs')
        predictions = {row['ordinal']: row for row in candidate['predictions']}
        if len(predictions) != 18 or len(candidate['predictions']) != 18:
            raise ValueError('Candidate membership differs')
        for case in freeze['cases']:
            projected = predictions[case['ordinal']]
            if (projected['story_sha256'] != case['story_sha256'] or
                    projected['baseline_score_sha256'] != case.get('score_sha256') or
                    projected['verdicts_sha256'] != case.get('verdicts_sha256')):
                raise ValueError('Candidate input binding differs')
            value = projected['candidate']
            if value is not None and (type(value) not in (int, float) or not 0 <= value <= 100):
                raise ValueError('Candidate score differs')
            case['candidate'] = value
    raw = checked(args.reference, REFERENCE_SHA)
    refs, invalid, agreement = reference_rows(raw, freeze['cases'])
    output = {'policy': 'sitw_rated_development_analysis_v1', 'freeze_sha256': args.freeze_sha256,
              'reference_sha256': REFERENCE_SHA, 'planned_stories': 18,
              'completed_stories': freeze['completed'], 'invalid_or_missing_rating_rows_by_axis': dict(invalid),
              'within_story_source_reader_agreement': agreement,
              'axes': compare(freeze['cases'], refs),
              'limitations': ['Released source labels are not authenticated people or reader presentation.',
                              'Reference CSV was decoded before predictions; this is development, not unused confirmation.',
                              'Pairs share stories, prompts and readers; they are not independent observations.',
                              'Direct uses a 1–7 integer scale and CWR a 0–100 score; ties are not comparable precision.',
                              'CWR global score is not a direct measurement of each secondary axis.',
                              'Freeze binds saved bytes but does not establish native receipt authenticity or original process join.']}
    if candidate is not None:
        output['candidate_freeze_sha256'] = args.candidate_freeze_sha256
        output['candidate_common_axes'] = compare(freeze['cases'], refs, candidate=True)
        output['limitations'].append('The candidate is a current-runtime projection of existing verdicts, not a new vote.')
    data = (json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    print(json.dumps({'sha256': sha(data), 'completed_stories': freeze['completed'],
                      'liking': output['axes']['liking']}))


if __name__ == '__main__':
    main()
