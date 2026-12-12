"""Describe agreement with a held-out rating stream on the exposed subset."""
from fractions import Fraction
from itertools import combinations
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys

if len(sys.argv) != 2:
    raise SystemExit('usage: rater-pair-agreement.py <private-storyboard-directory>')
source = Path(__file__).resolve().with_name('rater-recount.py')
if hashlib.sha256(source.read_bytes()).hexdigest() != '3542cb09ea1fdc8ab8172ae04209ab4234523f743929d8777cc03676d765b0de':
    raise ValueError('Rater recount source differs')
old_out, old_argv = sys.stdout, sys.argv
capture = io.BytesIO()
sys.stdout = io.TextIOWrapper(capture, encoding='utf-8', write_through=True)
sys.argv = [str(source), old_argv[1]]
try:
    state = runpy.run_path(str(source), run_name='rater_source')
    sys.stdout.flush()
    previous = capture.getvalue()
finally:
    sys.stdout, sys.argv = old_out, old_argv
if hashlib.sha256(previous).hexdigest() != '779ad097f1c79a0b506040a705ce0cc2330d791ce854a3b30ff39cf96626d319':
    raise ValueError('Previously published rater summary differs')
rows = state['rows']
results = {}
for held in range(3):
    other = [i for i in range(3) if i != held]
    predictors = {'held_stream': held, 'source_dsi': 4, 'source_word_count': 5}
    stats = {name: {'agree': 0, 'disagree': 0, 'prediction_ties': 0} for name in predictors}
    tied_reference = 0
    for a, b in combinations(rows, 2):
        target = sum(a[i] - b[i] for i in other)
        if target == 0:
            tied_reference += 1
            continue
        for name, i in predictors.items():
            delta = a[i] - b[i]
            key = 'prediction_ties' if delta == 0 else ('agree' if delta * target > 0 else 'disagree')
            stats[name][key] += 1
    strict = len(rows) * (len(rows)-1) // 2 - tied_reference
    for value in stats.values():
        if sum(value.values()) != strict:
            raise ValueError('Pair accounting mismatch')
        value['half_tie_credit'] = float((Fraction(value['agree']) + Fraction(value['prediction_ties'], 2))/strict)
    results['ABC'[held]] = {'reference_ties': tied_reference, 'strict_reference_pairs': strict, 'predictors': stats}
result = {'policy': 'storyboard_exposed_leave_stream_out_v1', 'stories': len(rows),
          'prior_rater_summary_sha256': hashlib.sha256(previous).hexdigest(), 'held_out_stream': results,
          'limitations': ['Previously exposed, nonrandom, single picture group; pairs share stories and rating streams.',
            'Rater identity and independence are not authenticated; two-stream mean is a descriptive reference, not truth.',
            'These are not confidence intervals, independent replications, a universal human ceiling or CWR accuracy.',
            'Predictors and references are compared on the same stories; source metric implementation and source provenance remain unverified.']}
sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+'\n').encode())
