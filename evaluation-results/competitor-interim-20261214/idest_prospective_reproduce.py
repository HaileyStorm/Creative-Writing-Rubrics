"""Analyze the preregistered within-language IDEST comparison from frozen inputs."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import random
import sys

ROOT = Path(sys.argv[1]).resolve()
METHODS = ('canonical', 'confidence_projection', 'direct', 'inverse_words')
PLAN = '402914c3f192cc37bd5fb4dadc9598c7d623ee79f89e0ea48bdadc62f9009f4a'
SELECTION = '1532de4aef81ca5c717712d3d070c8605f59da0d6b3596747183626577c5893b'
BOOTSTRAP_SEED = 20261214
BOOTSTRAP_DRAWS = 2000

def sha(raw): return hashlib.sha256(raw).hexdigest()
def read(path, expected):
    raw = path.read_bytes()
    if sha(raw) != expected: raise ValueError('Input hash differs: ' + path.name)
    return json.loads(raw)
def direction(a, b): return (a > b) - (a < b)

def group_counts(rows):
    counts = {m: Counter() for m in METHODS}
    ref_ties = 0
    for x, y in combinations(rows, 2):
        actual = direction(x['reference'], y['reference'])
        if not actual:
            ref_ties += 1
            continue
        for method in METHODS:
            predicted = direction(x[method], y[method])
            counts[method]['tie' if not predicted else 'match' if predicted == actual else 'opposite'] += 1
    return counts, ref_ties

def credit(counts):
    total = sum(counts.values())
    return None if total == 0 else Fraction(2 * counts['match'] + counts['tie'], 2 * total)

def compare(freeze, refs):
    if (freeze.get('policy') != 'idest_prospective_prediction_freeze_v2' or
        freeze.get('plan_sha256') != PLAN or freeze.get('selection_sha256') != SELECTION or
        refs.get('policy') != 'idest_prospective_reference_projection_v2' or
        refs.get('selection_sha256') != SELECTION or len(freeze['cases']) != 36):
        raise ValueError('Frozen policies or planned inventory differ')
    predictions = {x['ordinal']: x for x in freeze['cases']}
    if len(predictions) != 36 or set(predictions) != set(range(1, 37)):
        raise ValueError('Prediction identities differ')
    seen, by_language = set(), defaultdict(list)
    missing_reference = 0
    for ref in refs['cases']:
        n = ref['ordinal']
        if n in seen or n not in predictions: raise ValueError('Duplicate reference identity')
        seen.add(n)
        pred = predictions[n]
        if (pred['state'] != 'completed' or pred['story_sha256'] != ref['story_sha256'] or
            any(pred[k] is None for k in ('canonical', 'confidence_projection', 'direct')) or
            type(pred['words']) is not int or pred['words'] <= 0):
            raise ValueError('Common prediction binding differs')
        if ref['reader_mean'] is None:
            missing_reference += 1
            continue
        target = Decimal(ref['reader_mean'])
        if not target.is_finite() or not 1 <= target <= 9: raise ValueError('Invalid reference')
        row = {'reference': target, 'canonical': Fraction(str(pred['canonical'])),
               'confidence_projection': Fraction(pred['confidence_projection']),
               'direct': Fraction(pred['direct']), 'inverse_words': Fraction(1, pred['words'])}
        if not (0 <= row['canonical'] <= 100 and 0 <= row['confidence_projection'] <= 1 and 1 <= row['direct'] <= 9):
            raise ValueError('Prediction outside declared scale')
        by_language[ref['language']].append(row)
    groups = sorted(by_language)
    if len(groups) != 6: raise ValueError('Not all language groups have a comparable case')
    languages, exact_credits, totals = {}, {}, {m: Counter() for m in METHODS}
    for group in groups:
        rows = by_language[group]
        counts, ties = group_counts(rows)
        values = {m: credit(counts[m]) for m in METHODS}
        if any(value is None for value in values.values()): raise ValueError('No strict reference pairs in a group')
        exact_credits[group] = values
        for m in METHODS: totals[m].update(counts[m])
        languages[group] = {'cases': len(rows), 'possible_pairs': len(rows)*(len(rows)-1)//2,
                            'reference_ties': ties,
                            'methods': {m: {'credit': float(values[m]), **dict(counts[m])} for m in METHODS}}
    mean = {m: sum(exact_credits[g][m] for g in groups) / len(groups)
            for m in METHODS}
    rng = random.Random(BOOTSTRAP_SEED)
    draws = {m: [] for m in METHODS}
    diffs = {'candidate_minus_canonical': [], 'candidate_minus_direct': []}
    for _ in range(BOOTSTRAP_DRAWS):
        sample_credits = {m: [] for m in METHODS}
        for group in groups:
            rows = by_language[group]
            sampled = [rows[rng.randrange(len(rows))] for _ in rows]
            counts, _ = group_counts(sampled)
            for m in METHODS: sample_credits[m].append(credit(counts[m]))
        if any(v is None for values in sample_credits.values() for v in values): continue
        avg = {m: float(sum(sample_credits[m]) / len(groups)) for m in METHODS}
        for m in METHODS: draws[m].append(avg[m])
        diffs['candidate_minus_canonical'].append(avg['confidence_projection'] - avg['canonical'])
        diffs['candidate_minus_direct'].append(avg['confidence_projection'] - avg['direct'])
    def interval(values):
        values = sorted(values)
        if not values: return None
        return [values[int((len(values)-1)*0.025)], values[int((len(values)-1)*0.975)]]
    values = [row for group in groups for row in by_language[group]]
    occupancy = {}
    for method, low, high in (('canonical', 0, 100), ('confidence_projection', 0, 1), ('direct', 1, 9)):
        lo, hi = Fraction(low), Fraction(high)
        edge = (hi - lo) / 10
        vals = [r[method] for r in values]
        occupancy[method] = {'count': len(vals), 'near_floor': sum(v <= lo+edge for v in vals),
                             'near_ceiling': sum(v >= hi-edge for v in vals),
                             'minimum': float(min(vals)), 'maximum': float(max(vals))}
    improvement = mean['confidence_projection'] - mean['canonical']
    vs_direct = mean['confidence_projection'] - mean['direct']
    enough = all(len(by_language[g]) >= 4 for g in groups)
    return {'policy': 'idest_prospective_comprehensibility_comparison_v2',
            'planned_cases': 36, 'planned_within_language_pairs': 90,
            'completed_cases': freeze['completed'], 'common_cases_with_reference': len(values),
            'reference_missing': missing_reference, 'per_language': languages,
            'equal_language_credit': {m: float(mean[m]) for m in METHODS},
            'pooled_pair_counts': {m: dict(totals[m]) for m in METHODS}, 'score_occupancy': occupancy,
            'candidate_minus_canonical': float(improvement), 'candidate_minus_direct': float(vs_direct),
            'practical_screen_met': bool(enough and improvement >= Fraction(5, 100) and vs_direct >= Fraction(-3, 100)),
            'practical_screen_enough_common_cases': enough,
            'bootstrap': {'seed': BOOTSTRAP_SEED, 'draws_planned': BOOTSTRAP_DRAWS,
                          'draws_usable': len(draws['canonical']),
                          'equal_language_credit_intervals': {m: interval(draws[m]) for m in METHODS},
                          'paired_difference_intervals': {k: interval(v) for k, v in diffs.items()}},
            'limitations': ['Uncalibrated confidence interpretation; not a full-rubric assessment.',
                'Bootstrap resamples cases within each language; shared readers and source selection limit inference.',
                'Published examples and earlier exposure are not exhaustively known; no candidate promotion follows.',
                'Missing predictions and references are not model or reader ties.']}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--reference-sha256', required=True)
    args = parser.parse_args(sys.argv[2:])
    freeze = read(ROOT / 'predictions-merged-v2.private.json', args.freeze_sha256)
    refs = read(ROOT / 'selected-reference-merged-v2.private.json', args.reference_sha256)
    if refs.get('freeze_sha256') != args.freeze_sha256: raise ValueError('Reference freeze differs')
    result = compare(freeze, refs)
    result.update(freeze_sha256=args.freeze_sha256, reference_sha256=args.reference_sha256)
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    sys.stdout.buffer.write(raw)

if __name__ == '__main__': main()
