"""Compare frozen novel-passage predictions with the released coder ratings."""
import argparse
from collections import Counter
import csv
import hashlib
import itertools
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN_SHA = 'dadb0d0cb518e2de1c6495bb6de5a52c0f7649c231fe926c7ceade0cf8b27c6b'
SOURCE_SHA = '35e10c7755bdf1ee611902bae7387af441dd8cae056414c1b1a9d02bb5e42ccd'
DIMENSIONS = ('agency', 'event', 'world')
CODERS = ('AY', 'ML', 'LM')
GENRES = ('NOVEL-CONT', 'NOVEL19C')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def validate_freeze(freeze, plan):
    if (freeze.get('policy') != 'narradetect_novel_prediction_freeze_v1'
            or freeze.get('plan_sha256') != PLAN_SHA or freeze.get('source_sha256') != SOURCE_SHA
            or freeze.get('planned_cases') != 12 or freeze.get('completed_cases') != 12
            or freeze.get('reference_ratings_interpreted') is not False):
        raise ValueError('Incompatible or incomplete prediction freeze')
    rows = freeze['cases']
    if len(rows) != 12 or [r['ordinal'] for r in rows] != list(range(1, 13)):
        raise ValueError('Prediction inventory differs')
    if len({r['source_id'] for r in rows}) != 12:
        raise ValueError('Duplicate source identity')
    for row, spec in zip(rows, plan['cases']):
        if any(row[k] != spec[k] for k in ('ordinal', 'source_id', 'genre', 'artifact')):
            raise ValueError('Prediction and source identity differ')
        if set(row['direct']) != set(DIMENSIONS) or set(row['cwr']) != set(DIMENSIONS):
            raise ValueError('Prediction dimensions differ')
        if any(type(x) is not int or not 1 <= x <= 5 for x in row['direct'].values()):
            raise ValueError('Unsupported direct state')
        if any(x not in ('YES', 'NO', 'NOT_APPLICABLE', 'CANNOT_ASSESS') for x in row['cwr'].values()):
            raise ValueError('Unsupported CWR state')
    if Counter(r['genre'] for r in rows) != Counter({'NOVEL-CONT': 6, 'NOVEL19C': 6}):
        raise ValueError('Genre inventory differs')


def rating(value):
    text = value.strip()
    if text in ('', 'NA', 'N/A'):
        return None
    if text in ('1', '2', '3', '4', '5'):
        return int(text)
    if text in ('1.0', '2.0', '3.0', '4.0', '5.0'):
        return int(text[0])
    raise ValueError('Unexpected human rating representation')


def analyze(rows, references):
    result = {}
    for dimension in DIMENSIONS:
        human_states = {coder: Counter() for coder in CODERS}
        direct_states = Counter()
        cwr_states = Counter()
        for row in rows:
            direct_states[str(row['direct'][dimension])] += 1
            cwr_states[row['cwr'][dimension]] += 1
            for coder in CODERS:
                value = references[row['source_id']][coder][dimension]
                human_states[coder]['unknown' if value is None else str(value)] += 1
        genres = {}
        for genre in GENRES:
            members = [r for r in rows if r['genre'] == genre]
            exclusions, totals = Counter(), {'direct': Counter(), 'cwr': Counter()}
            for a, b in itertools.combinations(members, 2):
                for coder in CODERS:
                    ha = references[a['source_id']][coder][dimension]
                    hb = references[b['source_id']][coder][dimension]
                    da, db = a['direct'][dimension], b['direct'][dimension]
                    ca, cb = a['cwr'][dimension], b['cwr'][dimension]
                    if ha is None or hb is None or ha == 3 or hb == 3:
                        exclusions['human_unsure_or_missing'] += 1
                    elif ha == hb:
                        exclusions['human_tie'] += 1
                    elif da == 3 or db == 3:
                        exclusions['direct_unsure'] += 1
                    elif ca not in ('YES', 'NO') or cb not in ('YES', 'NO'):
                        exclusions['cwr_unavailable'] += 1
                    else:
                        reference = (ha > hb) - (ha < hb)
                        for name, pa, pb in (('direct', da, db), ('cwr', int(ca == 'YES'), int(cb == 'YES'))):
                            direction = (pa > pb) - (pa < pb)
                            totals[name]['tie' if direction == 0 else 'agreement' if direction == reference else 'opposition'] += 1
            arms = {}
            for name, counts in totals.items():
                n = sum(counts.values())
                arms[name] = {'agreement': counts['agreement'], 'opposition': counts['opposition'],
                              'tie': counts['tie'], 'evaluable': n,
                              'mean_credit': (counts['agreement'] + counts['tie'] / 2) / n if n else None}
            if arms['direct']['evaluable'] != arms['cwr']['evaluable'] or sum(exclusions.values()) + arms['direct']['evaluable'] != 45:
                raise ValueError('Matched denominator does not reconcile')
            genres[genre] = {'planned_pair_coder_slots': 45, 'exclusions': dict(exclusions), 'arms': arms}
        pooled = {}
        for arm in ('direct', 'cwr'):
            counts = Counter()
            for group in genres.values():
                for key in ('agreement', 'opposition', 'tie'):
                    counts[key] += group['arms'][arm][key]
            n = sum(counts.values())
            pooled[arm] = {**dict(counts), 'evaluable': n,
                           'mean_credit': (counts['agreement'] + counts['tie'] / 2) / n if n else None}
        result[dimension] = {'human_states_by_coder': {k: dict(v) for k, v in human_states.items()}, 'direct_states': dict(direct_states),
                             'cwr_states': dict(cwr_states), 'planned_pair_coder_slots': 90,
                             'genres': genres, 'pooled': pooled}
    return result


def analyze_overall(rows, references, saved_models):
    """Compare three vectors by their sums; released field order is not assumed."""
    names = ('direct', 'saved_gpt', 'saved_llama')
    distributions = {name: Counter() for name in names}
    vectors = {}
    for row in rows:
        identity = row['source_id']
        vectors[identity] = {'direct': [row['direct'][d] for d in DIMENSIONS], **saved_models[identity]}
        for name, vector in vectors[identity].items():
            if len(vector) != 3 or any(type(x) is not int or not 1 <= x <= 5 for x in vector):
                raise ValueError('Unsupported saved model vector')
            for value in vector:
                distributions[name][str(value)] += 1
    groups = {}
    for genre in GENRES:
        members = [r for r in rows if r['genre'] == genre]
        exclusions = Counter()
        totals = {name: Counter() for name in names}
        for a, b in itertools.combinations(members, 2):
            for coder in CODERS:
                ha = [references[a['source_id']][coder][d] for d in DIMENSIONS]
                hb = [references[b['source_id']][coder][d] for d in DIMENSIONS]
                if any(x is None or x == 3 for x in ha + hb):
                    exclusions['human_unsure_or_missing'] += 1
                elif sum(ha) == sum(hb):
                    exclusions['human_tie'] += 1
                elif any(3 in vectors[row['source_id']][name] for row in (a, b) for name in names):
                    exclusions['model_unsure'] += 1
                else:
                    reference = (sum(ha) > sum(hb)) - (sum(ha) < sum(hb))
                    for name in names:
                        pa, pb = (sum(vectors[row['source_id']][name]) for row in (a, b))
                        direction = (pa > pb) - (pa < pb)
                        totals[name]['tie' if direction == 0 else 'agreement' if direction == reference else 'opposition'] += 1
        methods = {}
        for name, counts in totals.items():
            n = sum(counts.values())
            methods[name] = {'agreement': counts['agreement'], 'opposition': counts['opposition'],
                             'tie': counts['tie'], 'evaluable': n,
                             'mean_credit': (counts['agreement'] + counts['tie'] / 2) / n if n else None}
        ns = {v['evaluable'] for v in methods.values()}
        if len(ns) != 1 or sum(exclusions.values()) + ns.pop() != 45:
            raise ValueError('Overall matched denominator does not reconcile')
        groups[genre] = {'planned_pair_coder_slots': 45, 'exclusions': dict(exclusions), 'methods': methods}
    pooled = {}
    for name in names:
        counts = Counter()
        for group in groups.values():
            for key in ('agreement', 'opposition', 'tie'):
                counts[key] += group['methods'][name][key]
        n = sum(counts.values())
        pooled[name] = {**dict(counts), 'evaluable': n,
                        'mean_credit': (counts['agreement'] + counts['tie'] / 2) / n if n else None}
    return {'planned_pair_coder_slots': 90, 'model_state_distributions': {k: dict(v) for k, v in distributions.items()},
            'genres': groups, 'pooled': pooled,
            'limitations': 'Dataset-supplied model values lack independently verified item-level provider receipts; released field order is not assumed. CWR has no composite in this analysis.'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('study_directory', type=Path)
    parser.add_argument('--freeze-sha256', required=True)
    args = parser.parse_args()
    global HERE
    HERE = args.study_directory.resolve()
    plan_raw = (HERE / 'narradetect-frozen-requests-v1/plan.json').read_bytes()
    freeze_raw = (HERE / 'narradetect-predictions-freeze-v1.json').read_bytes()
    if sha(plan_raw) != PLAN_SHA or sha(freeze_raw) != args.freeze_sha256:
        raise ValueError('Plan or prediction freeze differs')
    plan, freeze = json.loads(plan_raw), json.loads(freeze_raw)
    validate_freeze(freeze, plan)  # All prediction checks precede reference access.
    source = HERE / 'NarraDetect_Scalar_AllModels.original.csv'
    if sha(source.read_bytes()) != SOURCE_SHA:
        raise ValueError('Reference source differs')
    wanted = {r['source_id']: r for r in freeze['cases']}
    references, saved_models = {}, {}
    with source.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            identifier = row['ID']
            if identifier not in wanted:
                continue
            spec = wanted[identifier]
            text = row['TEXT'].encode('utf-8')
            if (identifier in references or row['GENRE'] != spec['genre'] or
                    {'bytes': len(text), 'sha256': sha(text)} != spec['artifact']):
                raise ValueError('Selected source binding differs')
            references[identifier] = {coder: {d: rating(row[f'{coder}_{d}']) for d in DIMENSIONS} for coder in CODERS}
            saved_models[identifier] = {}
            for name, field in (('saved_gpt', 'gpt.ordinal'), ('saved_llama', 'Llama.3.8B.ordinal')):
                words = row[field].split()
                if len(words) != 3 or any(x not in ('1', '2', '3', '4', '5') for x in words):
                    raise ValueError('Unexpected released model vector')
                saved_models[identifier][name] = [int(x) for x in words]
    if set(references) != set(wanted):
        raise ValueError('Selected references incomplete')
    result = {'policy': 'narradetect_novel_matched_pair_coder_v1', 'freeze_sha256': sha(freeze_raw),
              'source_sha256': SOURCE_SHA, 'cases': 12, 'dimensions': analyze(freeze['cases'], references),
              'secondary_overall': analyze_overall(freeze['cases'], references, saved_models),
              'limitations': ['Development comparison; published aggregate results already exposed.',
                              'CWR craft leaves and narrativity ratings measure related but different constructs.',
                              'Three means unsure and is excluded from the primary common-complete comparisons.',
                              'Repeated coders and passages make the 90 slots dependent; no population inference.',
                              'Whole CSV rows are parsed transiently; only selected reference ratings are interpreted.',
                              'No claim of independent confirmation or whole-novel quality.']}
    payload = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    import sys
    sys.stdout.buffer.write(payload)


if __name__ == '__main__':
    main()
