"""Compare saved confidence components within identical poetry verdict patterns.

This is a post-hoc analysis of the already exposed 28-poem on006648 imagery
expansion. It reads the retained private predictions and reader means, checks
the saved admissions, scores and verdicts, and writes aggregate-only output.
"""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

PLAN = 'b6fb7e9028a7afb6c43a521be8150146c8d15a8aed7cc792c0503838452ab520'
PRED = '82380c962d2b3892b949ee8f77f242569016bdce2b34789b23b17b118acf7817'
REF = '6314498344bce861a89f67cc3c97ef3f018fbe7d901431cb31775ee150b0d1ba'
PREFIX = 'form.poetry.general_poetry.'
IMAGERY = {PREFIX + 'image_concrete', PREFIX + 'image_relation'}
OTHER = {PREFIX + x for x in ('compression', 'diction', 'figurative', 'no_cliche')}
METHODS = ('canonical', 'full_confidence', 'imagery_confidence', 'other_confidence', 'direct', 'words')


def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Source hash differs: ' + path.name)
    return raw


def sign(a, b):
    return (a > b) - (a < b)


def fraction_project(questions, ids):
    num = den = Fraction()
    for key in ids:
        q = questions[key]
        state = q['verdict']
        if state in ('NOT_APPLICABLE', 'CANNOT_ASSESS'):
            continue
        if state not in ('YES', 'NO'):
            raise ValueError('Unexpected state')
        confidence, weight = Fraction(str(q['confidence'])), Fraction(str(q['weight']))
        if not 0 <= confidence <= 1 or weight <= 0:
            raise ValueError('Unexpected confidence or weight')
        num += weight * (confidence if state == 'YES' else 1 - confidence)
        den += weight
    if not den:
        raise ValueError('No applicable assessed weight')
    return num / den


def pair_counts(rows, pairs):
    reader_ties = sum(sign(rows[i]['reader'], rows[j]['reader']) == 0 for i, j in pairs)
    return {'possible_pairs': len(pairs), 'reader_ties': reader_ties,
            'strict_pairs': len(pairs) - reader_ties}


def summarize(rows, pairs, seed):
    counts = {method: Counter() for method in METHODS}
    entries = []
    for i, j in pairs:
        truth = sign(rows[i]['reader'], rows[j]['reader'])
        if not truth:
            continue
        directions = {key: sign(rows[i][key], rows[j][key]) for key in METHODS}
        for key, direction in directions.items():
            counts[key]['tie' if not direction else 'agree' if direction == truth else 'oppose'] += 1
        entries.append((i, j, truth, directions))
    comparisons = ('canonical', 'full_confidence', 'direct', 'other_confidence', 'words')
    rng = Random(seed)
    draws = {key: [] for key in comparisons}
    for _ in range(4000):
        mult = Counter(rng.randrange(len(rows)) for _ in rows)
        total = 0
        diffs = dict.fromkeys(comparisons, 0)
        for i, j, truth, directions in entries:
            weight = mult[i] * mult[j]
            if not weight:
                continue
            total += weight
            for key in comparisons:
                diffs[key] += weight * truth * (directions['imagery_confidence'] - directions[key])
        if total:
            for key in comparisons:
                draws[key].append(Fraction(diffs[key], 2 * total))
    intervals = {}
    for key, values in draws.items():
        values.sort()
        intervals[key] = [float(values[int((len(values) - 1) * p)]) for p in (.025, .975)] if values else None
    return {
        'possible_pairs': len(pairs),
        'reader_ties': len(pairs) - len(entries),
        'strict_pairs': len(entries),
        'methods': {key: {'agree': c['agree'], 'tie': c['tie'], 'oppose': c['oppose'],
                          'credit': float(Fraction(2 * c['agree'] + c['tie'], 2 * len(entries))) if entries else None}
                    for key, c in counts.items()},
        'poem_bootstrap': {'seed': seed, 'replicates': 4000, 'valid': len(draws['canonical']),
                           'undefined': 4000 - len(draws['canonical']),
                           'imagery_minus_percentile_95': intervals,
                           'scope': 'Poems resampled jointly; reader means and same-pattern eligibility fixed.'},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study-dir', type=Path, required=True)
    parser.add_argument('--live-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    pred = json.loads(read(args.study_dir / 'predictions-v1.private.json', PRED))
    ref = json.loads(read(args.study_dir / 'reader-means-v1.private.json', REF))
    if (pred.get('policy') != 'on006648_imagery_expansion_predictions_v1'
            or pred.get('plan_sha256') != PLAN
            or pred.get('original_state') != 'completed'
            or pred.get('replayed_native_receipts') != 56
            or pred.get('planned_cases') != 28
            or pred.get('planned_arms') != 56
            or pred.get('reference_values_opened') is not False
            or ref.get('policy') != 'on006648_expansion_reader_means_v1'
            or ref.get('plan_sha256') != PLAN
            or ref.get('predictions_sha256') != PRED
            or ref.get('reader_values_opened_only_for_model_complete_cases') != 28):
        raise ValueError('Unexpected source binding')
    rows = []
    for p, r in zip(pred['rows'], ref['case_means'], strict=True):
        if p['case_id'] != r['case_id'] or p['story_sha256'] != r['story_sha256']:
            raise ValueError('Case mismatch')
        case = args.live_dir / p['case_id'] / 'cwr'
        admission = json.loads(read(case.parent / 'cwr.admitted.json', p['cwr']['admission_sha256']))
        if (admission['case'] != p['ordinal'] or admission['arm'] != 'cwr'
                or admission['seal']['score_sha256'] != p['cwr']['score_sha256']):
            raise ValueError('Admission binding differs')
        score = json.loads(read(case / 'score.json', p['cwr']['score_sha256']))
        verdicts = [json.loads(line) for line in read(case / 'verdicts.jsonl', admission['seal']['verdicts_sha256']).splitlines() if line.strip()]
        if len(score['domains']) != 1 or len(verdicts) != 6 or score['status'] != 'SCORED':
            raise ValueError('Unexpected scoring')
        questions = {q['question_id']: q for q in score['domains'][0]['questions']}
        if set(questions) != IMAGERY | OTHER or set(questions) != set(p['cwr']['states']):
            raise ValueError('Leaf bank differs')
        if len({v['question_id'] for v in verdicts}) != 6:
            raise ValueError('Duplicate verdict')
        for verdict in verdicts:
            q = questions[verdict['question_id']]
            if (verdict['verdict'] != q['verdict'] or q['verdict'] != p['cwr']['states'][verdict['question_id']]
                    or q['confidence'] != verdict['confidence']):
                raise ValueError('Verdict differs')
        mean = r['panels']['all_behavioral']['mean_exact']
        if mean is None or p['direct']['score'] is None:
            raise ValueError('Incomplete common support')
        rows.append({'pattern': tuple(questions[key]['verdict'] for key in sorted(questions)),
                     'type': p['type'],
                     'canonical': Fraction(str(p['cwr']['score'])),
                     'full_confidence': fraction_project(questions, IMAGERY | OTHER),
                     'imagery_confidence': fraction_project(questions, IMAGERY),
                     'other_confidence': fraction_project(questions, OTHER),
                     'direct': Fraction(str(p['direct']['score'])),
                     'words': Fraction(str(p['words'])),
                     'reader': Fraction(str(mean))})
    if len(rows) != 28:
        raise ValueError('Unexpected case count')
    all_pairs = list(combinations(range(len(rows)), 2))
    same = [(i, j) for i, j in all_pairs if rows[i]['pattern'] == rows[j]['pattern']]
    same_type = [(i, j) for i, j in same if rows[i]['type'] == rows[j]['type']]
    cross = [(i, j) for i, j in all_pairs if rows[i]['pattern'] != rows[j]['pattern']]
    if any(rows[i]['canonical'] != rows[j]['canonical'] for i, j in same):
        raise ValueError('Same-pattern canonical scores differ')
    result = {
        'policy': 'poetry_confidence_same_verdict_pattern_expansion_v1',
        'plan_sha256': PLAN,
        'prediction_sha256': PRED,
        'reference_sha256': REF,
        'analyzer_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'cases': len(rows),
        'pattern_counts': sorted(Counter(row['pattern'] for row in rows).values(), reverse=True),
        'overall': pair_counts(rows, all_pairs),
        'all_cases': summarize(rows, all_pairs, 20261217),
        'cross_pattern': summarize(rows, cross, 20261219),
        'same_pattern': summarize(rows, same, 20261217),
        'same_pattern_same_type': summarize(rows, same_type, 20261218),
        'limits': [
            'Post-hoc analysis of the already-exposed 28-poem expansion, not a prespecified or independent confirmation.',
            'The four comparison leaves include figurative language and may also measure imagery.',
            'Same verdicts do not establish equal evidence or control what the model considered.',
            'Confidence is self-reported; reader means are fixed and pairs share poems and readers.',
        ],
    }
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as out:
        out.write(raw)
    print('aggregate_sha256', sha256(raw).hexdigest())
    print(json.dumps({'patterns': result['pattern_counts'], 'overall': result['overall'],
                      'same_pattern': result['same_pattern'],
                      'same_pattern_same_type': result['same_pattern_same_type']}, sort_keys=True))


if __name__ == '__main__':
    main()
