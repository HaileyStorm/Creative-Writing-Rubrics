"""Analyze frozen CLEAR predictions and selectively projected teacher references."""
import argparse
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import math
import os
from pathlib import Path
import random

SELECTION_SHA = '1ff5b5698b045338d20880729b3d942f8961dd6a54e73726a4bf0c034a473896'
METHODS = ('canonical', 'confidence_projection', 'direct', 'flesch', 'inverse_words')

def digest(raw): return sha256(raw).hexdigest()
def load(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected: raise ValueError('Changed input: ' + path.name)
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result: raise ValueError('Duplicate JSON key')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Nonfinite JSON')))
def direction(x, y): return (x > y) - (x < y)
def pair_stats(rows, predicate=lambda x, y: True):
    counts = {m: Counter({'match': 0, 'opposite': 0, 'tie': 0}) for m in METHODS}
    reference_ties = eligible = 0
    for a, b in combinations(rows, 2):
        if not predicate(a, b): continue
        eligible += 1
        truth = direction(a['reference'], b['reference'])
        if not truth: reference_ties += 1; continue
        for method in METHODS:
            prediction = direction(a[method], b[method])
            counts[method]['tie' if not prediction else 'match' if prediction == truth else 'opposite'] += 1
    return counts, reference_ties, eligible
def credit(count):
    n = sum(count.values())
    return Fraction(2 * count['match'] + count['tie'], 2 * n) if n else None
def midranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [None] * len(values); i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]: j += 1
        rank = (i + 1 + j) / 2
        for pos in order[i:j]: ranks[pos] = rank
        i = j
    return ranks
def spearman(x, y):
    if len(x) < 2: return None
    a, b = midranks(x), midranks(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    cov = sum((u-ma)*(v-mb) for u, v in zip(a, b))
    va = sum((u-ma)**2 for u in a); vb = sum((v-mb)**2 for v in b)
    return cov / math.sqrt(va * vb) if va and vb else None
def bootstrap(rows):
    rng = random.Random(20261216); samples = {m: [] for m in METHODS}
    diffs = {m: [] for m in ('canonical', 'direct', 'flesch')}
    for _ in range(2000):
        sample = [rows[rng.randrange(len(rows))] for _ in rows]
        counts, _, _ = pair_stats(sample); scores = {m: credit(counts[m]) for m in METHODS}
        if any(value is None for value in scores.values()): continue
        for m in METHODS: samples[m].append(float(scores[m]))
        for m in diffs: diffs[m].append(float(scores['confidence_projection'] - scores[m]))
    def interval(values):
        if not values: return None
        values.sort(); return [values[(len(values)-1)*p//1000] for p in (25, 975)]
    return {'seed': 20261216, 'planned_draws': 2000, 'usable_draws': len(samples['canonical']),
            'method_intervals': {m: interval(v) for m, v in samples.items()},
            'candidate_minus_intervals': {m: interval(v) for m, v in diffs.items()},
            'interpretation': 'Conditional passage resampling with fixed model predictions and fitted teacher estimates; not rater uncertainty.'}

def compare(frozen, references, selection):
    predictions = {p['ordinal']: p for p in frozen['cases']}
    sources = {p['ordinal']: p for p in selection['cases']}
    if set(predictions) != set(range(1, 31)) or set(sources) != set(predictions):
        raise ValueError('Case identity mismatch')
    refs = {p['ordinal']: p for p in references['cases']}
    if len(refs) != len(references['cases']) or not set(refs) <= set(predictions):
        raise ValueError('Duplicate or unexpected reference identity')
    rows, missing = [], Counter()
    for ordinal in sorted(predictions):
        p, ref = predictions[ordinal], refs.get(ordinal)
        if p['state'] != 'completed': missing['not_completed'] += 1; continue
        if any(p[k] is None for k in ('canonical', 'confidence_projection', 'direct')):
            missing['missing_prediction'] += 1; continue
        if ref is None: missing['reference_not_projected'] += 1; continue
        if ref['teacher_ease'] is None: missing['teacher_ease_missing'] += 1; continue
        if ref['flesch'] is None: missing['flesch_missing'] += 1; continue
        if type(p['words']) is not int or p['words'] <= 0: raise ValueError('Invalid presented word count')
        row = {'reference': Fraction(Decimal(ref['teacher_ease'])),
               'canonical': Fraction(str(p['canonical'])), 'confidence_projection': Fraction(p['confidence_projection']),
               'direct': Fraction(p['direct']), 'flesch': Fraction(Decimal(ref['flesch'])),
               'inverse_words': Fraction(1, p['words']),
               'se': None if ref['teacher_se'] is None else float(Decimal(ref['teacher_se'])),
               'author': sources[ordinal]['author']}
        if not 0 <= row['canonical'] <= 100 or not 0 <= row['confidence_projection'] <= 1 or not 1 <= row['direct'] <= 9:
            raise ValueError('Prediction outside its declared scale')
        if row['se'] is not None and (not math.isfinite(row['se']) or row['se'] < 0):
            raise ValueError('Invalid standard error')
        rows.append(row)
    counts, ref_ties, eligible = pair_stats(rows)
    values = {m: credit(counts[m]) for m in METHODS}
    strict = eligible - ref_ties
    valid = len(rows) >= 24 and strict >= 100 and all(v is not None for v in values.values())
    candidate = values['confidence_projection']
    passed = None if not valid else (candidate - values['canonical'] >= Fraction(5,100)
              and candidate - values['direct'] >= Fraction(-3,100)
              and candidate - values['flesch'] >= Fraction(-3,100))
    occupancy = {}
    for method, low, high in (('canonical', 0, 100), ('confidence_projection', 0, 1), ('direct', 1, 9)):
        a, b = Fraction(low), Fraction(high); edge = (b-a)/10
        vals = [r[method] for r in rows]
        occupancy[method] = {'count': len(vals), 'near_floor': sum(v <= a+edge for v in vals),
                             'near_ceiling': sum(v >= b-edge for v in vals),
                             'minimum': float(min(vals)) if vals else None,
                             'maximum': float(max(vals)) if vals else None}
    def separated(a, b):
        return (a['se'] is not None and b['se'] is not None and
                abs(float(a['reference'] - b['reference'])) > math.hypot(a['se'], b['se']))
    separated_counts, separated_ties, separated_pairs = pair_stats(rows, separated)
    authors = Counter(r['author'] for r in rows if r['author'])
    return {'policy': 'clear_readability_comparison_v1', 'planned': 30,
            'completed': frozen['completed'], 'common': len(rows), 'missingness': dict(missing),
            'reference_ties': ref_ties, 'strict_reference_pairs': strict,
            'methods': {m: {'pair_counts': dict(counts[m]),
                            'pair_credit': None if values[m] is None else float(values[m]),
                            'spearman': spearman([r[m] for r in rows], [r['reference'] for r in rows])}
                        for m in METHODS},
            'candidate_minus': {m: None if candidate is None or values[m] is None else float(candidate-values[m])
                                for m in ('canonical', 'direct', 'flesch', 'inverse_words')},
            'score_occupancy': occupancy, 'practical_screen_defined': valid, 'practical_screen_met': passed,
            'bootstrap': bootstrap(rows) if rows else None,
            'author_concentration': {'distinct_known_authors': len(authors), 'largest_known_author_count': max(authors.values(), default=0),
                                     'missing_author': sum(not r['author'] for r in rows)},
            'descriptive_separation': {'eligible_pairs': separated_pairs, 'reference_ties': separated_ties,
                'method_pair_counts': {m: dict(separated_counts[m]) for m in METHODS},
                'caveat': 'Difference exceeds quadrature of reported marginal SEs; correlations and pairwise uncertainty are not known.'},
            'limitations': ['Teacher-fitted reading-ease estimates are not direct student comprehension or overall writing quality.',
                            'Public source may have been seen during model training; teachers and source authors can be shared.',
                            'The generic direct prompt and source teacher instruction target different populations.',
                            'The candidate and canonical scores share judgments; small sample and missingness limit inference.']}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--reference-sha256', required=True)
    parser.add_argument('--study-dir', type=Path, required=True); parser.add_argument('--selection-file', type=Path, required=True); parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    frozen = load(args.study_dir / 'predictions-v1.private.json', args.freeze_sha256)
    refs = load(args.study_dir / 'selected-reference-v1.private.json', args.reference_sha256)
    selection = load(args.selection_file, SELECTION_SHA)
    if refs.get('freeze_sha256') != args.freeze_sha256 or refs.get('selection_sha256') != SELECTION_SHA:
        raise ValueError('Reference projection is not bound to the prediction freeze')
    result = compare(frozen, refs, selection)
    result.update(freeze_sha256=args.freeze_sha256, reference_sha256=args.reference_sha256,
                  analyzer_sha256=digest(Path(__file__).read_bytes()))
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as out: out.write(raw); out.flush(); os.fsync(out.fileno())
    print(json.dumps({'aggregate_sha256': digest(raw), 'common_cases': result['common'],
                      'practical_screen_met': result['practical_screen_met']}))

if __name__ == '__main__': main()
