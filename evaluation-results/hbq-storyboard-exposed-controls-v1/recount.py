"""Compare saved metrics on previously exposed Storyboard rows; output aggregates only."""
from fractions import Fraction
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit('usage: recount.py <private-storyboard-directory>')
ROOT = Path(sys.argv[1]).resolve()
SOURCE = ROOT / 'StoryboardData.source.sav'
MANIFEST = ROOT / 'blind-pilot-inputs-20261211/manifest.json'
for path, expected in ((SOURCE, 'c4bb0b736323879b02eb5e4a66cf9c797b4b273834c16142dbb6f34070460916'),
                       (MANIFEST, '083417708823f451e9f58113603e344a3d5235ff310a1f786f07986c8bca6113')):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Source or manifest changed')
selected = {(x['item'], x['source_id']) for x in json.loads(MANIFEST.read_bytes())['cases']}
sys.path.insert(0, str(ROOT / 'reader-deps'))
import pyreadstat
ids, _ = pyreadstat.read_sav(str(SOURCE), usecols=['id', 'Item'], row_limit=47, output_format='dict')
keys = [(item.strip(), int(ident)) for item, ident in zip(ids['Item'], ids['id'])]
preview = (ROOT / 'FILE_PREVIEW_20261211.md').read_text(encoding='utf-8')
section = preview.split('following IDs:', 1)[1].split('(47 distinct', 1)[0]
exposed = {('1A', int(x)) for x in re.findall(r'\d+', section)}
if len(keys) != 47 or len(set(keys)) != 47 or set(keys) != exposed or set(keys) & selected:
    raise ValueError('Previously exposed and selected identity sets differ')
fields = ['CAT_raterA', 'CAT_raterB', 'CAT_raterC', 'CAT', 'DSI_mean', 'WordCount']
data, _ = pyreadstat.read_sav(str(SOURCE), usecols=fields, row_limit=47, output_format='dict')

def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    result = [None] * len(values)
    pos = 0
    while pos < len(order):
        end = pos + 1
        while end < len(order) and values[order[end]] == values[order[pos]]:
            end += 1
        rank = (pos + 1 + end) / 2
        for index in order[pos:end]:
            result[index] = rank
        pos = end
    return result

def spearman(a, b):
    if len(a) != len(b) or len(a) < 2:
        return None
    x, y = ranks(a), ranks(b)
    xm, ym = sum(x) / len(x), sum(y) / len(y)
    xx, yy = sum((v-xm)**2 for v in x), sum((v-ym)**2 for v in y)
    return sum((u-xm)*(v-ym) for u, v in zip(x, y)) / math.sqrt(xx*yy) if xx and yy else None

rows = []
for i in range(47):
    nums = [data[f][i] for f in fields]
    if not all(isinstance(x, (int, float)) and math.isfinite(x) for x in nums):
        continue
    a, b, c, composite, dsi, words = nums
    if not all(x == int(x) and 1 <= x <= 7 for x in (a, b, c)) or words <= 0:
        continue
    if abs((a+b+c)/3-composite) > 1e-9:
        continue
    rows.append((Fraction(int(a+b+c), 3), dsi, words))
if len(rows) < 2:
    raise ValueError('Insufficient complete records')
ties = 0
acc = {'source_dsi': {'credit': Fraction(), 'prediction_ties': 0},
       'source_word_count': {'credit': Fraction(), 'prediction_ties': 0}}
valid_pairs = 0
for a, b in combinations(rows, 2):
    direction = (a[0] > b[0]) - (a[0] < b[0])
    if direction == 0:
        ties += 1
        continue
    valid_pairs += 1
    for index, name in ((1, 'source_dsi'), (2, 'source_word_count')):
        pred = (a[index] > b[index]) - (a[index] < b[index])
        acc[name]['prediction_ties'] += pred == 0
        acc[name]['credit'] += Fraction(1, 2) if pred == 0 else int(pred == direction)
methods = {}
for index, name in ((1, 'source_dsi'), (2, 'source_word_count')):
    methods[name] = {'spearman': spearman([r[index] for r in rows], [r[0] for r in rows]),
                     'pair_credit': float(acc[name]['credit']/valid_pairs) if valid_pairs else None,
                     'prediction_ties': acc[name]['prediction_ties']}
result = {'policy': 'storyboard_exposed_group_controls_v1', 'preview_rows': 47,
          'excluded_incomplete_or_invalid': 47-len(rows), 'complete_rows': len(rows),
          'reference_tied_pairs': ties, 'strict_reference_pairs': valid_pairs,
          'methods': methods,
          'limitations': ['One already exposed picture group; selected pilot cases excluded.',
            'Source-reported predictor and rater fields, not independently authenticated.',
            'Pairs share stories and raters; not independent votes or confidence intervals.',
            'No CWR outputs are available for this cohort; DSI was developed on related data.',
            'Human criterion is creativity under the original picture task, not general literary quality.',
            'Post-hoc development description, not independent confirmation or a fitted model.']}
raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
sys.stdout.buffer.write(raw)
