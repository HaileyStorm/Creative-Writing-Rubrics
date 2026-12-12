"""Compare source word-count field with whitespace counts on exposed rows."""
from fractions import Fraction
import hashlib
import io
from itertools import combinations
import json
import math
from pathlib import Path
import runpy
import sys

if len(sys.argv) != 3:
    raise SystemExit('usage: audit.py <published-recount.py> <private-storyboard-directory>')
source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != '45130bef0cb07828fb0ecbceff6ad18f77732ad91fe04c2b5a6a2cd805818324':
    raise ValueError('Unexpected existing recount')
old_out, old_argv = sys.stdout, sys.argv
buf = io.BytesIO()
sys.stdout = io.TextIOWrapper(buf, encoding='utf-8', write_through=True)
sys.argv = [str(source), old_argv[2]]
try:
    state = runpy.run_path(str(source), run_name='existing_recount')
    sys.stdout.flush()
    raw = buf.getvalue()
finally:
    sys.stdout, sys.argv = old_out, old_argv
if hashlib.sha256(raw).hexdigest() != '446910a23bafd1d1ae065c4b8fd5257968f1cc75eab2b537cfefc90f8a40ee95':
    raise ValueError('Existing exposed-row result did not reproduce')
values = state['data']
texts, _ = state['pyreadstat'].read_sav(str(state['SOURCE']), usecols=['text'], row_limit=47, output_format='dict')
if len(texts['text']) != 47:
    raise ValueError('Unexpected text count')
rows = []
character_matches_47 = 0
for i, text in enumerate(texts['text']):
    if isinstance(text, str) and values['WordCount'][i] == len(text):
        character_matches_47 += 1
    nums = [values[f][i] for f in state['fields']]
    if not all(isinstance(x, (int, float)) and math.isfinite(x) for x in nums):
        continue
    a, b, c, composite, dsi, words = nums
    if not all(x == int(x) and 1 <= x <= 7 for x in (a,b,c)) or words <= 0:
        continue
    if abs((a+b+c)/3-composite) > 1e-9:
        continue
    if not isinstance(text, str) or not text.strip():
        raise ValueError('Invalid exposed text')
    rows.append((Fraction(int(a+b+c), 3), words, len(text.split())))
if len(rows) != 46:
    raise ValueError('Complete sample differs')
strict = ref_tied = same = opposite = source_tie = whitespace_tie = 0
source_credit = whitespace_credit = Fraction()
for a,b in combinations(rows,2):
    ref = (a[0]>b[0])-(a[0]<b[0])
    if ref == 0:
        ref_tied += 1
        continue
    strict += 1
    left = (a[1]>b[1])-(a[1]<b[1])
    right = (a[2]>b[2])-(a[2]<b[2])
    source_tie += left == 0
    whitespace_tie += right == 0
    same += left == right
    opposite += left*right == -1
    source_credit += Fraction(1,2) if left == 0 else int(left == ref)
    whitespace_credit += Fraction(1,2) if right == 0 else int(right == ref)
differences = [r[2]-r[1] for r in rows]
result = {'policy':'storyboard_exposed_source_wordcount_audit_v1', 'stories':len(rows),
          'prior_aggregate_sha256':hashlib.sha256(raw).hexdigest(),
          'source_and_whitespace_counts_equal':sum(x == 0 for x in differences),
          'source_matches_python_character_length_first_47':character_matches_47,
          'difference_range_whitespace_minus_source':[min(differences),max(differences)],
          'source_vs_whitespace_spearman':state['spearman']([r[1] for r in rows],[r[2] for r in rows]),
          'human_mean_spearman':{'source':state['spearman']([r[0] for r in rows],[r[1] for r in rows]),
                                 'whitespace':state['spearman']([r[0] for r in rows],[r[2] for r in rows])},
          'reference_tied_pairs':ref_tied,'strict_reference_pairs':strict,
          'strict_pair_direction_same':same,'strict_pair_direction_opposite':opposite,
          'source_ties':source_tie,'whitespace_ties':whitespace_tie,
          'half_tie_pair_credit':{'source':float(source_credit/strict),'whitespace':float(whitespace_credit/strict)},
          'limitations':['Post-hoc comparison on the same previously exposed, nonrandom picture group; no CWR predictions.',
                         'Whitespace count is a declared alternative, not proof of the source authors tokenization or displayed text.',
                         'Stories and rater streams recur; no independent confirmation or general accuracy follows.',
                         'Only first 47 previously exposed source texts are decoded, with selected pilot identities excluded by prior recount.']}
sys.stdout.buffer.write((json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
