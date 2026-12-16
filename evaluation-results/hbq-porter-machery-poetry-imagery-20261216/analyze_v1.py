"""Analyze frozen predictions against the no-label imagery reference."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import itertools
import json
import os
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent
PLAN = '88f9e297dd73c5f2964e728abd4897695758d77471c726169c4558b6e21f4198'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(name, expected):
    raw = (ROOT / name).read_bytes()
    if sha(raw) != expected:
        raise ValueError('Input bytes changed')
    return json.loads(raw)


def score(rows, key):
    counts = Counter()
    for a, b in itertools.combinations(rows, 2):
        human = (a['human'] > b['human']) - (a['human'] < b['human'])
        if not human:
            counts['reference_ties'] += 1
            continue
        predicted = (a[key] > b[key]) - (a[key] < b[key])
        counts['tie' if not predicted else 'agree' if human == predicted else 'oppose'] += 1
    n = sum(counts[k] for k in ('agree', 'tie', 'oppose'))
    return {'strict_pairs': n, 'reference_ties': counts['reference_ties'],
            'agree': counts['agree'], 'tie': counts['tie'], 'oppose': counts['oppose'],
            'credit': Fraction(2 * counts['agree'] + counts['tie'], 2 * n) if n else None}


def endpoints(values, lo, hi):
    near = Fraction(hi - lo, 10)
    return {'available': len(values), 'distinct': len(set(values)),
            'floor': sum(x == lo for x in values), 'ceiling': sum(x == hi for x in values),
            'near_floor': sum(x <= lo + near for x in values),
            'near_ceiling': sum(x >= hi - near for x in values)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prediction-sha256', required=True)
    parser.add_argument('--reference-sha256', required=True)
    args = parser.parse_args()
    pred = read('predictions-v1.private.json', args.prediction_sha256)
    ref = read('reference-v1.private.json', args.reference_sha256)
    if (pred.get('policy') != 'porter_machery_imagery_predictions_v1' or pred.get('plan_sha256') != PLAN
            or pred.get('replayed_native_receipts') != 20 or pred.get('reference_values_interpreted') is not False
            or ref.get('policy') != 'porter_machery_no_label_imagery_reference_v1'
            or ref.get('prediction_sha256') != args.prediction_sha256):
        raise ValueError('Freeze/reference binding mismatch')
    refs = {r['ordinal']: r for r in ref['rows']}
    if len(refs) != 10 or {r['ordinal'] for r in pred['rows']} != set(refs) or len(pred['rows']) != 10:
        raise ValueError('Item inventory differs')
    rows = []
    for r in pred['rows']:
        h, c, d, w = refs[r['ordinal']]['imagery_mean'], r['cwr']['canonical'], r['direct'], r['words']
        if h is None or c is None or d is None or w is None:
            continue
        row = {'human': Fraction(str(h)), 'cwr': Fraction(str(c)),
               'direct': Fraction(str(d)), 'words': Fraction(str(w))}
        if not (1 <= row['human'] <= 7 and 0 <= row['cwr'] <= 100 and
                row['direct'].denominator == 1 and 1 <= row['direct'] <= 7 and row['words'] > 0):
            raise ValueError('Values outside known ranges')
        rows.append(row)
    results = {k: score(rows, k) for k in ('cwr', 'direct', 'words')}
    n = results['direct']['strict_pairs']
    if any(v['strict_pairs'] != n for v in results.values()):
        raise ValueError('Pair denominators differ')
    dc = results['direct']['credit'] - results['cwr']['credit'] if n else None
    dw = results['direct']['credit'] - results['words']['credit'] if n else None
    screen = ('not_evaluated' if len(rows) < 8 or n < 20 else
              'passed' if dc >= Fraction(1, 20) and dw >= 0 else 'failed')
    rng = random.Random(20261216)
    boot = {'direct_minus_cwr': [], 'direct_minus_words': []}
    for _ in range(2000):
        sample = [rows[rng.randrange(len(rows))] for _ in rows]
        values = {k: score(sample, k)['credit'] for k in results}
        if all(v is not None for v in values.values()):
            boot['direct_minus_cwr'].append(float(values['direct'] - values['cwr']))
            boot['direct_minus_words'].append(float(values['direct'] - values['words']))
    intervals = {}
    for key, values in boot.items():
        values.sort()
        intervals[key] = [values[int(.025 * (len(values)-1))], values[int(.975 * (len(values)-1))]] if values else None
    for result in results.values():
        if result['credit'] is not None:
            result['credit'] = float(result['credit'])
    output = {'policy': 'porter_machery_imagery_analysis_v1', 'prediction_sha256': args.prediction_sha256,
              'reference_sha256': args.reference_sha256, 'planned_poems': 10, 'matched_poems': len(rows),
              'methods_common_pairs': results, 'direct_minus_cwr': float(dc) if dc is not None else None,
              'direct_minus_words': float(dw) if dw is not None else None, 'poem_bootstrap_95': intervals,
              'endpoints': {'cwr': endpoints([r['cwr'] for r in rows], 0, 100),
                            'direct': endpoints([r['direct'] for r in rows], 1, 7)},
              'valid_reader_count_distribution': dict(Counter(str(r['valid_singleton_ratings']) for r in ref['rows'])),
              'screen': screen,
              'limitations': 'Exposed development source; ten poems, shared readers and dependent pairs. '
                             'Bootstrap conditions on observed reader means. Survey imagery and model vividness '
                             'are related, distinct constructs; model and human presentation differ.'}
    raw = (json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with (ROOT / 'analysis-v1.json').open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({'analysis_sha256': sha(raw), 'matched': len(rows), 'strict_pairs': n, 'screen': screen}))


if __name__ == '__main__':
    main()
