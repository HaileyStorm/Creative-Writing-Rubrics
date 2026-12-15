"""Independently recount published pair partitions from frozen private inputs."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path

PINS = {'predictions-v1.private.json': '9ef1bf259c831ca399a4ac474e32d58fa6b1192898f635ee120a85bfc106e173',
        'references-v1.private.json': 'ef01d35f253c852268e8360b15c2606a77f45cef095c841ebfcdff0666598591',
        'aggregate-v1.json': '473ed0c529cd55979152c6e73fa63721493cf0f6059c2d0cfa03e9fdff08c411'}
METHODS = ('canonical', 'projection', 'direct', 'words', 'author')

def load(root, name):
    raw = (root / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError('source changed: ' + name)
    return json.loads(raw)

def sign(x): return (x > 0) - (x < 0)

def ranks(values):
    return [Fraction(1 + sum(y < x for y in values) + sum(y <= x for y in values), 2) for x in values]

def rho(x, y):
    a, b = ranks(x), ranks(y)
    am, bm = sum(a)/len(a), sum(b)/len(b)
    ax, bx = [float(z-am) for z in a], [float(z-bm) for z in b]
    den = math.sqrt(sum(z*z for z in ax)*sum(z*z for z in bx))
    return sum(z*w for z,w in zip(ax,bx)) / den if den else None

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--study-root', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    pred, ref, aggregate = (load(a.study_root, name) for name in PINS)
    if ref['prediction_sha256'] != PINS['predictions-v1.private.json'] or aggregate['reference_sha256'] != PINS['references-v1.private.json']:
        raise ValueError('freeze mismatch')
    rows = []
    for n, (x, y) in enumerate(zip(pred['rows'], ref['rows'], strict=True), 1):
        if x['ordinal'] != n or y['ordinal'] != n or x['sourceKey'] != y['sourceKey'] or y['human_mean'] is None or y['human_rating_count'] != 5 or y['distinct_rater_count'] != 5:
            raise ValueError('case or reference mismatch')
        rows.append({'human': Fraction(y['human_mean']), 'canonical': Fraction(str(x['cwr']['canonical'])),
                     'projection': Fraction(x['cwr']['confidence_projection']), 'direct': Fraction(x['direct']),
                     'words': x['words'], 'author': Fraction(str(y['author_model']))})
    if len(rows) != 40:
        raise ValueError('cohort size mismatch')
    counts = {m: Counter() for m in METHODS}
    ties = 0
    for left, right in combinations(rows, 2):
        h = sign(left['human'] - right['human'])
        if not h:
            ties += 1
            continue
        for method in METHODS:
            d = sign(left[method] - right[method])
            counts[method]['tie' if not d else 'correct' if d == h else 'wrong'] += 1
    strict = 780 - ties
    prior = aggregate['author_model_common_subset']
    if prior['matched_cases'] != 40 or prior['strict_reference_pairs'] != strict or prior['reference_ties'] != ties:
        raise ValueError('published population mismatch')
    metrics = {}
    for method in METHODS:
        c = counts[method]
        expected = {k: c[k] for k in ('correct', 'tie', 'wrong')}
        if any(prior['counts'][method].get(k, 0) != v for k, v in expected.items()):
            raise ValueError('pair recount mismatch: ' + method)
        credit = float(Fraction(2*c['correct'] + c['tie'], 2*strict))
        correlation = rho([x[method] for x in rows], [x['human'] for x in rows])
        if abs(credit - prior['pair_credit'][method]) > 1e-12 or abs(correlation - prior['spearman'][method]) > 1e-12:
            raise ValueError('metric recount mismatch: ' + method)
        metrics[method] = {'counts': expected, 'pair_credit': credit, 'spearman': correlation}
    out = {'policy': 'plotguided_independent_pair_recount_v1', 'source_sha256': PINS,
           'cases': len(rows), 'strict_pairs': strict, 'human_ties': ties, 'methods': metrics,
           'limitations': 'Recounts saved values, not original provider execution, reader independence or bootstrap intervals.'}
    raw = (json.dumps(out, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with a.output.open('xb') as f: f.write(raw)
    print(json.dumps({'sha256': hashlib.sha256(raw).hexdigest(), 'cases': len(rows), 'strict_pairs': strict, 'human_ties': ties}))

if __name__ == '__main__': main()
