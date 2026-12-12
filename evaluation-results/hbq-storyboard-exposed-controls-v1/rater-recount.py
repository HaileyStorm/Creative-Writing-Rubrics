"""Recount rater-stream sensitivity from the same private source as recount.py."""
import hashlib
import io
import json
import math
from pathlib import Path
import runpy
import sys

if len(sys.argv) != 2:
    raise SystemExit('usage: rater-recount.py <private-storyboard-directory>')
script = Path(__file__).resolve().with_name('recount.py')
if hashlib.sha256(script.read_bytes()).hexdigest() != '45130bef0cb07828fb0ecbceff6ad18f77732ad91fe04c2b5a6a2cd805818324':
    raise ValueError('Baseline recount differs')
saved_stdout, saved_argv = sys.stdout, sys.argv
memory = io.BytesIO()
sys.stdout = io.TextIOWrapper(memory, encoding='utf-8', write_through=True)
sys.argv = [str(script), saved_argv[1]]
try:
    state = runpy.run_path(str(script), run_name='baseline_source')
    sys.stdout.flush()
    baseline = memory.getvalue()
finally:
    sys.stdout = saved_stdout
    sys.argv = saved_argv
if hashlib.sha256(baseline).hexdigest() != '446910a23bafd1d1ae065c4b8fd5257968f1cc75eab2b537cfefc90f8a40ee95':
    raise ValueError('Baseline result differs')
data = state['data']
fields = ['CAT_raterA', 'CAT_raterB', 'CAT_raterC', 'CAT', 'DSI_mean', 'WordCount']
rows = []
for i in range(47):
    nums = [data[f][i] for f in fields]
    if not all(isinstance(x, (int, float)) and math.isfinite(x) for x in nums):
        continue
    a, b, c, mean, dsi, words = nums
    if (not all(x == int(x) and 1 <= x <= 7 for x in (a, b, c))
            or words <= 0 or abs((a+b+c)/3-mean) > 1e-9):
        continue
    rows.append(nums)
if len(rows) != len(state['rows']) or len(rows) != 46:
    raise ValueError('Common complete sample differs from baseline')
corr = state['spearman']
columns = [[r[i] for r in rows] for i in range(6)]
names = ('A', 'B', 'C')
result = {
    'policy': 'storyboard_exposed_rater_sensitivity_v1',
    'stories': len(rows),
    'baseline_aggregate_sha256': hashlib.sha256(baseline).hexdigest(),
    'rater_pair_spearman': {names[i] + '_' + names[j]: corr(columns[i], columns[j])
                            for i in range(3) for j in range(i+1, 3)},
    'predictor_spearman_by_rater_stream': {
        predictor: {names[i]: corr(columns[j], columns[i]) for i in range(3)}
        for predictor, j in (('source_dsi', 4), ('source_word_count', 5))
    },
    'predictor_spearman': corr(columns[4], columns[5]),
    'limitations': [
        'The three source fields are labeled rater streams; stable identities and independence are not authenticated.',
        'One selected previously exposed picture group, not a population estimate or independent confirmation.',
        'Rank correlations are descriptive and do not establish agreement on absolute scores, causation or CWR accuracy.',
        'Source DSI and word count are retained fields; their actual implementations were not independently reconstructed.',
    ],
}
sys.stdout.buffer.write((json.dumps(result, indent=2, sort_keys=True, allow_nan=False)+'\n').encode())
