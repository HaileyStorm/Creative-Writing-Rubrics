"""Examine the prior referents ablation on the exposed 32-story follow-up."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random

PINS = {
    'predictions-v1.private.json': '68f97e64e4d0885867ef27f8208e3955067a3dcef6f2ce5fd841dd7e039eea3c',
    'references-v1.private.json': '3fa14cf5ae07e7d1ea068373a3dd6b739cddff7a638aeea68b7132fb96d417ae',
    'prepared-v1/plan.json': '24bee391a135469e02d480e3bf352ca9183fb5fe59e7d8798501c23e779d35b9',
}
PREFIX = 'core.coherence_and_comprehensibility.'
REFERENTS = PREFIX + 'referents'
LOCAL = PREFIX + 'local_sequence'


def load(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Changed input: ' + str(path))
    return json.loads(raw)


def direction(a, b):
    return (a > b) - (a < b)


def evaluate(rows, target):
    methods = ('full', 'without_referents', 'local', 'direct', 'direct_full', 'direct_without')
    counts = {key: Counter() for key in methods}
    pairs = []
    human_ties = 0
    for i, j in combinations(range(len(rows)), 2):
        left, right = rows[i], rows[j]
        human = direction(left[target], right[target])
        if human == 0:
            human_ties += 1
            continue
        credits = {}
        for key in methods:
            a, b = left[key], right[key]
            if a is None or b is None:
                counts[key]['unavailable'] += 1
                continue
            order = direction(a, b)
            state = 'tie' if not order else 'correct' if order == human else 'opposite'
            counts[key][state] += 1
            credits[key] = 1 if state == 'tie' else 2 if state == 'correct' else 0
        pairs.append((i, j, credits))
    result = {'strict_pairs': len(pairs), 'human_ties': human_ties, 'methods': {}}
    for key, c in counts.items():
        n = c['correct'] + c['tie'] + c['opposite']
        result['methods'][key] = {'correct': c['correct'], 'tie': c['tie'],
            'opposite': c['opposite'], 'unavailable': c['unavailable'],
            'credit': float(Fraction(2*c['correct'] + c['tie'], 2*n)) if n else None}
    # Resample whole stories, not the dependent story pairs.
    rng = random.Random(20261215)
    diffs = []
    for _ in range(5000):
        freq = [0] * len(rows)
        for _ in rows:
            freq[rng.randrange(len(rows))] += 1
        num = den = 0
        for i, j, values in pairs:
            if 'full' not in values or 'without_referents' not in values:
                continue
            weight = freq[i] * freq[j]
            num += weight * (values['without_referents'] - values['full'])
            den += 2 * weight
        if den:
            diffs.append(num / den)
    diffs.sort()
    result['without_minus_full_bootstrap_95'] = [diffs[int(.025*(len(diffs)-1))], diffs[int(.975*(len(diffs)-1))]]
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.source.resolve()
    predictions, references, plan = [load(root / path, pin) for path, pin in PINS.items()]
    if (predictions['plan_sha256'] != PINS['prepared-v1/plan.json']
        or references['prediction_sha256'] != PINS['predictions-v1.private.json']
        or predictions['native_receipts_replayed'] != 64):
        raise ValueError('Freeze binding differs')
    rows = []
    states = Counter()
    ids = None
    for i, (prediction, reference, case) in enumerate(zip(
            predictions['cases'], references['cases'], plan['cases'], strict=True), 1):
        if any(record['ordinal'] != i for record in (prediction, reference, case)) or any(
            prediction[key] != reference[key] or reference[key] != case[key] for key in ('sourceKey', 'storyID')):
            raise ValueError('Case identity differs')
        if any(reference[target]['state'] != 'accepted' for target in ('holistic', 'incremental')):
            raise ValueError('Reference unavailable')
        score = load(root / f'live-v1/case-{i:03d}/cwr/score.json', prediction['cwr']['score_sha256'])
        if score['status'] != 'SCORED' or score['hard_gate_status'] != 'VALID' or len(score['domains']) != 1:
            raise ValueError('Score unavailable')
        questions = score['domains'][0]['questions']
        observed_ids = tuple(q['question_id'] for q in questions)
        if len(observed_ids) != 7 or len(set(observed_ids)) != 7 or (ids is not None and ids != observed_ids):
            raise ValueError('Question inventory differs')
        ids = observed_ids
        if REFERENTS not in ids or LOCAL not in ids:
            raise ValueError('Relevant criteria absent')
        components = {}
        for q in questions:
            qid, state = q['question_id'], q['verdict']
            if qid == REFERENTS:
                states[state] += 1
            if state in ('NOT_APPLICABLE', 'CANNOT_ASSESS'):
                components[qid] = None
                continue
            if state not in ('YES', 'NO') or type(q['confidence']) not in (int, float):
                raise ValueError('Invalid verdict')
            confidence, weight = Fraction(str(q['confidence'])), Fraction(str(q['weight']))
            if not 0 <= confidence <= 1 or weight <= 0:
                raise ValueError('Invalid confidence or weight')
            components[qid] = (weight, confidence if state == 'YES' else 1-confidence)
        def projection(exclude=None):
            selected = [value for key, value in components.items() if value is not None and key != exclude]
            return (sum((weight * value for weight, value in selected), Fraction()) /
                    sum((weight for weight, _ in selected), Fraction())) if selected else None
        full, without = projection(), projection(REFERENTS)
        if full != Fraction(prediction['cwr']['confidence_projection']):
            raise ValueError('Frozen prediction differs')
        if without is None:
            raise ValueError('Ablation unscorable')
        direct = prediction['direct']
        if type(direct) is not int or not 1 <= direct <= 5:
            raise ValueError('Direct rating invalid')
        local = components[LOCAL]
        row = {'full': full, 'without_referents': without, 'local': None if local is None else local[1],
               'direct': direct, 'direct_full': (direct, full), 'direct_without': (direct, without)}
        for target in ('holistic', 'incremental'):
            row[target] = reference[target]['consensus']
        rows.append(row)
    if len(rows) != 32:
        raise ValueError('Cohort size differs')
    results = {target: evaluate(rows, target) for target in ('holistic', 'incremental')}
    for target, expected in [('holistic', (401, 95, 341, 0, 60)), ('incremental', (346, 150, 303, 0, 43))]:
        found = results[target]
        full = found['methods']['full']
        if (found['strict_pairs'], found['human_ties'], full['correct'], full['tie'], full['opposite']) != expected:
            raise ValueError('Prior published comparison differs')
    result = {'policy': 'cohesentia_followup_referents_ablation_v1', 'cases': 32,
        'source_sha256': PINS, 'referents_states': dict(states), 'results': results,
        'limits': 'Post-hoc same-source analysis with shared stories and possibly shared readers. '
                  'The candidate was not the predeclared primary. Outputs reuse full-prompt judgments; '
                  'they do not show behavior of a shorter prompt, causation, or a promotion.'}
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as stream:
        stream.write(raw)
    print(json.dumps({'sha256': hashlib.sha256(raw).hexdigest(), 'results': results, 'referents_states': dict(states)}))


if __name__ == '__main__':
    main()
