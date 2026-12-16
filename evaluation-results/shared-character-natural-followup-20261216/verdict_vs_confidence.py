"""Post-hoc comparison of the saved verdict-only and confidence tie-breaks."""
import argparse
import csv
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import io
from itertools import combinations
import json
from pathlib import Path

FREEZE = '82a2e17c5064590ce0490c08b09c827bf205d8eb6f4bb763b7fbd0c5cc21b032'
SELECTION = 'bc1e58b1e9aaecb257473937213f31249d5dbd72d978abf50ccec0fa5d6f69d1'
REFERENCE = '0d8742afe2d30503900fcd3801ee41a485e54ac6916818cfde50e8a1ddccb3b7'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--prediction', type=Path, required=True)
parser.add_argument('--selection', type=Path, required=True)
parser.add_argument('--reference', type=Path, required=True)
args = parser.parse_args()

def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f'Changed input: {path.name}')
    return raw

pred = json.loads(read(args.prediction, FREEZE))
selection = json.loads(read(args.selection, SELECTION))['cases']
if pred['planned_cases'] != 32 or pred['completed_cases'] != 32 or len(selection) != 32:
    raise ValueError('Incomplete fixed study')
preds = {}
for row, selected in zip(pred['rows'], selection, strict=True):
    if any(row[k] != selected[k] for k in ('source_id', 'story_sha256', 'words')):
        raise ValueError('Prediction and selection disagree')
    preds[row['source_id']] = row
if len(preds) != 32:
    raise ValueError('Duplicate cases')
selected = {row['source_id']: row for row in selection}
ratings = {key: [] for key in selected}
csv_rows = csv.DictReader(io.StringIO(read(args.reference, REFERENCE).decode('utf-8-sig'), newline=''))
for row in csv_rows:
    ident = row['story_id']
    if ident not in selected:
        continue
    text = '\n'.join(row[f'sent{i}'] for i in range(1, 6))
    if row['type'] != 'Human' or sha256(text.encode()).hexdigest() != selected[ident]['story_sha256']:
        raise ValueError('Reference story differs')
    if row['clearness'].strip() in ('1', '2', '3', '4', '5'):
        ratings[ident].append(int(row['clearness'].strip()))
if any(not scores for scores in ratings.values()):
    raise ValueError('Missing selected reference')
means = {k: Fraction(sum(v), len(v)) for k, v in ratings.items()}
sign = lambda a, b: (a > b) - (a < b)
tables = {k: Counter() for k in ('direct', 'canonical', 'confidence', 'direct_then_canonical', 'direct_then_confidence', 'direct_then_length')}
tie_subset = {k: Counter() for k in ('canonical', 'confidence', 'length')}
counts = Counter()
for a, b in combinations(selection, 2):
    ia, ib = a['source_id'], b['source_id']
    human = sign(means[ia], means[ib])
    if not human:
        counts['reference_ties'] += 1
        continue
    x, y = preds[ia], preds[ib]
    if any(x[k] is None or y[k] is None for k in ('direct', 'canonical', 'seven')):
        raise ValueError('Missing prediction')
    direct = sign(x['direct'], y['direct'])
    canonical = sign(Fraction(str(x['canonical'])), Fraction(str(y['canonical'])))
    confidence = sign(Fraction(x['seven']), Fraction(y['seven']))
    length = sign(x['words'], y['words'])
    def add(counter, value):
        counter['tie' if value == 0 else 'match' if value == human else 'opposition'] += 1
    for name, value in {'direct': direct, 'canonical': canonical, 'confidence': confidence,
                        'direct_then_canonical': direct or canonical,
                        'direct_then_confidence': direct or confidence,
                        'direct_then_length': direct or length}.items():
        add(tables[name], value)
    if direct == 0:
        counts['direct_ties'] += 1
        for name, value in {'canonical': canonical, 'confidence': confidence, 'length': length}.items():
            add(tie_subset[name], value)
    counts['strict_pairs'] += 1

def summary(table, n):
    result = {}
    for name, tally in table.items():
        if sum(tally.values()) != n:
            raise ValueError('Pair accounting mismatch')
        result[name] = {key: tally[key] for key in ('match', 'tie', 'opposition')}
        result[name]['credit'] = str(Fraction(2*tally['match'] + tally['tie'], 2*n)) if n else None
    return result

if (counts['strict_pairs'], counts['reference_ties'], counts['direct_ties']) != (468, 28, 298):
    raise ValueError('Published population counts differ')
out = {'cases': 32, 'counts': dict(counts), 'all_strict_pairs': summary(tables, 468),
       'direct_tie_subset': summary(tie_subset, 298),
       'inputs': {'prediction_sha256': FREEZE, 'selection_sha256': SELECTION, 'reference_sha256': REFERENCE},
       'limitations': 'Post-hoc same-panel comparison, not calibrated confidence, independent validation, causal proof or a release decision. Pairs share stories/readers; the full reference CSV was decoded.'}
if out['all_strict_pairs']['direct']['credit'] != '229/468' or out['all_strict_pairs']['direct_then_confidence']['credit'] != '211/468':
    raise ValueError('Published comparisons do not reproduce')
print(json.dumps(out, indent=2, sort_keys=True))
