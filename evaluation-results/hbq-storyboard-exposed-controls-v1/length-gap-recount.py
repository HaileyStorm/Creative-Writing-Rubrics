"""Describe matched-pair performance by length gap on the exposed preview."""
from contextlib import redirect_stdout
from fractions import Fraction
import hashlib
import io
from itertools import combinations
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
import sys
if len(sys.argv) != 2:
    raise SystemExit('usage: length-gap-recount.py <private-storyboard-directory>')
source = HERE/'recount.py'
if hashlib.sha256(source.read_bytes()).hexdigest() != '45130bef0cb07828fb0ecbceff6ad18f77732ad91fe04c2b5a6a2cd805818324':
    raise ValueError('Baseline recount changed')
saved_stdout, saved_argv = sys.stdout, sys.argv
memory = io.BytesIO()
sys.stdout = io.TextIOWrapper(memory, encoding='utf-8', write_through=True)
sys.argv = [str(source), saved_argv[1]]
try:
    baseline = runpy.run_path(str(source), run_name='baseline_source')
    sys.stdout.flush()
    baseline_raw = memory.getvalue()
finally:
    sys.stdout = saved_stdout
    sys.argv = saved_argv
if hashlib.sha256(baseline_raw).hexdigest() != '446910a23bafd1d1ae065c4b8fd5257968f1cc75eab2b537cfefc90f8a40ee95':
    raise ValueError('Baseline result changed')
rows = baseline['rows']
if len(rows) != 46: raise ValueError('Common complete sample changed')
names = ('up_to_10_percent', 'over_10_to_25_percent', 'over_25_percent')
bins = {name: {'all_pairs': 0, 'reference_ties': 0, 'strict_pairs': 0,
               'dsi_credit': Fraction(), 'length_credit': Fraction(),
               'dsi_ties': 0, 'length_ties': 0} for name in names}
for a, b in combinations(rows, 2):
    # Relative gap uses the larger source WordCount field as denominator, without division.
    gap, longest = abs(a[2]-b[2]), max(a[2], b[2])
    name = names[0] if gap*10 <= longest else names[1] if gap*4 <= longest else names[2]
    bucket = bins[name]
    bucket['all_pairs'] += 1
    ref = (a[0] > b[0]) - (a[0] < b[0])
    if not ref:
        bucket['reference_ties'] += 1
        continue
    bucket['strict_pairs'] += 1
    for index, label in ((1, 'dsi'), (2, 'length')):
        direction = (a[index] > b[index]) - (a[index] < b[index])
        bucket[label+'_ties'] += direction == 0
        bucket[label+'_credit'] += Fraction(1, 2) if not direction else int(direction == ref)

prior = json.loads(baseline_raw)
if sum(x['all_pairs'] for x in bins.values()) != 1035 or sum(x['strict_pairs'] for x in bins.values()) != prior['strict_reference_pairs'] or sum(x['reference_ties'] for x in bins.values()) != prior['reference_tied_pairs']:
    raise ValueError('Pair inventory differs from saved baseline')
result_bins = {}
for name, x in bins.items():
    n = x['strict_pairs']
    result_bins[name] = {'all_pairs': x['all_pairs'], 'reference_ties': x['reference_ties'],
                         'strict_reference_pairs': n,
                         'dsi_pair_credit': float(x['dsi_credit']/n) if n else None,
                         'source_length_pair_credit': float(x['length_credit']/n) if n else None,
                         'dsi_prediction_ties': x['dsi_ties'], 'source_length_prediction_ties': x['length_ties'],
                         'source_length_minus_dsi_pair_credit': float((x['length_credit']-x['dsi_credit'])/n) if n else None}
result = {'policy': 'storyboard_exposed_length_gap_sensitivity_v2', 'stories': len(rows),
          'relative_gap_definition': 'absolute difference of the source WordCount fields divided by the larger source field; the field was independently found to equal decoded character count on all 411 source rows',
          'bins': result_bins,
          'baseline_aggregate_sha256': hashlib.sha256(baseline_raw).hexdigest(),
          'limitations': ['Post-hoc boundaries on one previously exposed picture group; selected pilot cases excluded.',
            'Each pair shares stories and rater fields with other pairs; no independence or confidence interval is implied.',
            'The source WordCount field was found to equal decoded character length; source DSI is not independently reconstructed and uses related data.',
            'A source-length gap conditions the sample and is not a causal adjustment or a CWR comparison.',
            'Reference is the mean of three recorded creativity fields, not general literary quality.']}
raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
sys.stdout.buffer.write(raw)
