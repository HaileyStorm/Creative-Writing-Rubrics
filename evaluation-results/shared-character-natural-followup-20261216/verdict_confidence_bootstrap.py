"""Conditional story-bootstrap sensitivity for the saved matched comparison."""
import argparse
from contextlib import redirect_stdout
from fractions import Fraction
from hashlib import sha256
import io
from itertools import combinations
import json
import random
import runpy
import sys
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--analysis', type=Path, required=True)
parser.add_argument('--prediction', type=Path, required=True)
parser.add_argument('--selection', type=Path, required=True)
parser.add_argument('--reference', type=Path, required=True)
args = parser.parse_args()
if sha256(args.analysis.read_bytes()).hexdigest() != '434de4c3cf5c6f133eff5819e4b15a1e6815ea0d7e88f2d4ffc10b0e00164501':
    raise ValueError('Existing analysis source changed')

# Reuse the source-bound analysis, including its checks against published totals.
original_argv = sys.argv
try:
    sys.argv = [str(args.analysis), '--prediction', str(args.prediction),
                '--selection', str(args.selection), '--reference', str(args.reference)]
    with redirect_stdout(io.StringIO()):
        base = runpy.run_path(str(args.analysis), run_name='cwr_existing_analysis')
finally:
    sys.argv = original_argv

selection, predictions, means = base['selection'], base['preds'], base['means']
if len(selection) != 32:
    raise ValueError('Expected the same completed 32-case panel')

def sign(a, b):
    return (a > b) - (a < b)

matrix = {}
for i, j in combinations(range(32), 2):
    ia, ib = selection[i]['source_id'], selection[j]['source_id']
    human = sign(means[ia], means[ib])
    if not human:
        continue
    a, b = predictions[ia], predictions[ib]
    direct = sign(a['direct'], b['direct'])
    canonical = sign(Fraction(str(a['canonical'])), Fraction(str(b['canonical'])))
    confidence = sign(Fraction(a['seven']), Fraction(b['seven']))
    def half_points(value):
        return 1 if value == 0 else 2 if value == human else 0
    matrix[i, j] = tuple(half_points(v) for v in (direct, direct or canonical, direct or confidence))
if len(matrix) != 468:
    raise ValueError('Strict pair population changed')
totals = [sum(v[k] for v in matrix.values()) for k in range(3)]
if totals != [458, 460, 422]:
    raise ValueError('Published comparison changed')

rng = random.Random(20261216)
samples = {'canonical_minus_direct': [], 'confidence_minus_direct': [],
           'confidence_minus_canonical': []}
skipped = 0
for _ in range(5000):
    draw = [rng.randrange(32) for _ in range(32)]
    sums = [0, 0, 0]
    n = 0
    for a, b in combinations(draw, 2):
        if a == b:
            continue
        pair = matrix.get((min(a, b), max(a, b)))
        if pair is None:
            continue
        n += 1
        for k in range(3):
            sums[k] += pair[k]
    if not n:
        skipped += 1
        continue
    for name, x, y in (('canonical_minus_direct', 1, 0),
                       ('confidence_minus_direct', 2, 0),
                       ('confidence_minus_canonical', 2, 1)):
        samples[name].append((sums[x] - sums[y]) / (2*n))

def bounds(values):
    values.sort()
    # Nearest-rank percentile; resamples with no strict pair are excluded.
    return [values[max(0, (len(values)*25 + 999)//1000 - 1)],
            values[max(0, (len(values)*975 + 999)//1000 - 1)]]

result = {'story_count': 32, 'strict_pairs': 468, 'seed': 20261216,
          'resamples': 5000, 'excluded_no_strict_pair': skipped,
          'point_difference': {'canonical_minus_direct': str(Fraction(1, 468)),
                               'confidence_minus_direct': str(Fraction(-18, 468)),
                               'confidence_minus_canonical': str(Fraction(-19, 468))},
          'conditional_95_percentile_intervals': {k: bounds(v) for k, v in samples.items()},
          'limits': 'Post-hoc bootstrap of selected stories conditional on these reader means; shared or repeated readers, source selection, and human-reference uncertainty are not resampled. Pairs are dependent. Not independent validation or a causal comparison.'}
print(json.dumps(result, indent=2, sort_keys=True))
