"""Decompose the published six-language credit difference using saved inputs."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import sys

from absolute_scale import PREDICTIONS, REFERENCES, read

root = Path(sys.argv[1])
pred = read(root / 'predictions-holdout-combined-v1.private.json', PREDICTIONS)
refs = read(root / 'selected-reference-holdout-combined-v1.private.json', REFERENCES)
rows = {p['ordinal']: p for p in pred['cases'] if p['state'] == 'completed'}
groups = defaultdict(list)
for ref in refs['cases']:
    p = rows.pop(ref['ordinal'])
    if ref['story_sha256'] != p['story_sha256']:
        raise ValueError('Story mismatch')
    groups[ref['language']].append((F(str(ref['reader_mean'])), F(str(p['canonical'])),
                                    F(p['confidence_projection'])))
if rows or len(groups) != 6 or len(refs['cases']) != 70 or refs['freeze_sha256'] != PREDICTIONS:
    raise ValueError('Panel mismatch')

order = (1, 0, -1)


def matrix(counts):
    return [[counts[i, j] for j in order] for i in order]


pooled = Counter()
result = {}
for lang, group in sorted(groups.items()):
    counts = Counter()
    for a, b in combinations(sorted(group), 2):
        if a[0] != b[0]:
            counts[tuple((y > x) - (y < x) for x, y in zip(a[1:], b[1:]))] += 1
    pooled.update(counts)
    result[lang] = matrix(counts)

if ([sum(r) for r in matrix(pooled)] != [55, 307, 6]
        or [sum(c) for c in zip(*matrix(pooled))] != [230, 36, 102]):
    raise ValueError('Published margins differ')
print(json.dumps({'rows': 'canonical', 'columns': 'confidence', 'order': ['match', 'tie', 'opposition'],
                  'pooled': matrix(pooled), 'by_language': result}, indent=2))
