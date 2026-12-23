"""Describe the standalone projection on the already opened clarity panel."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import combinations
import json
from pathlib import Path
import random
import runpy

# Pass the same three input arguments to the original checked study loader.
loader = Path(__file__).with_name('verdict_vs_confidence.py')
if sha256(loader.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != '434de4c3cf5c6f133eff5819e4b15a1e6815ea0d7e88f2d4ffc10b0e00164501':
    raise ValueError('Matched analysis changed')
with redirect_stdout(StringIO()):
    study = runpy.run_path(str(loader))

rows = list(study['preds'].values())
human = [(study['means'][r['source_id']] - 1) / 4 for r in rows]
scores = {
    'canonical': [F(str(r['canonical'])) / 100 for r in rows],
    'confidence': [F(r['seven']) for r in rows],
    'direct': [F(r['direct'] - 1, 4) for r in rows],
    'shorter': [-r['words'] for r in rows],
}
n = len(rows)
pairs = [(i, j) if human[i] > human[j] else (j, i)
         for i, j in combinations(range(n), 2) if human[i] != human[j]]
signs = {k: [(x[i] > x[j]) - (x[i] < x[j]) for i, j in pairs]
         for k, x in scores.items()}
errors = {k: [float(abs(a - b)) for a, b in zip(x, human)]
          for k, x in scores.items() if k != 'shorter'}
transition = Counter(zip(signs['canonical'], signs['confidence']))
methods = {}
for k, values in signs.items():
    methods[k] = dict(match=values.count(1), tie=values.count(0), opposition=values.count(-1))
    if k != 'shorter':
        expected = study['out']['all_strict_pairs'][k]
        if any(expected[a] != b for a, b in methods[k].items()):
            raise ValueError('Published partitions differ')
        methods[k].update(low=sum(x <= F(1, 10) for x in scores[k]),
                          high=sum(x >= F(9, 10) for x in scores[k]))

def estimate(counts):
    weights = [counts[i] * counts[j] for i, j in pairs]
    total = sum(weights)
    if not total:
        return {}
    stats = {'credit_' + k: .5 + sum(a*b for a, b in zip(v, weights)) / (2*total)
             for k, v in signs.items()}
    stats.update({'mae_' + k: sum(a*b for a, b in zip(v, counts)) / n
                  for k, v in errors.items()})
    for k in list(stats):
        metric, method = k.split('_')
        if method != 'confidence':
            stats[metric + '_confidence_minus_' + method] = stats[metric + '_confidence'] - stats[k]
    return stats


point = estimate([1]*n)
samples = {k: [] for k in point}
rng = random.Random(5401)
for _ in range(5000):
    counts = [0]*n
    for _ in range(n):
        counts[rng.randrange(n)] += 1
    for k, v in estimate(counts).items():
        samples[k].append(v)


def bounds(values):
    values.sort()
    return [round(values[(len(values)*p + 999)//1000 - 1], 6) for p in (25, 975)]


print(json.dumps({
    'inputs': study['out']['inputs'], 'stories': n, 'strict_pairs': len(pairs),
    'methods': methods, 'canonical_rows_confidence_columns_match_tie_opposition':
        [[transition[i, j] for j in (1, 0, -1)] for i in (1, 0, -1)],
    'seed': 5401, 'draws': 5000, 'usable': len(samples['credit_direct']),
    'point_and_story_percentiles': {k: [round(v, 6), *bounds(samples[k])] for k, v in point.items()},
    'repeat_grading': None,
}, indent=2, sort_keys=True))
