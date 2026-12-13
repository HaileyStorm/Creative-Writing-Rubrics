"""Recalculate reported half-credit rates from the published aggregate counts."""
import json
from fractions import Fraction
from pathlib import Path

data = json.loads((Path(__file__).parent / 'aggregate.json').read_text(encoding='utf-8'))
counts = data['counts']
n = counts['strict_reference_pairs']
for key in ('baseline', 'heuristic'):
    match, ties, opposite = (counts[key + suffix] for suffix in ('_match', '_tie', '_opposite'))
    if match + ties + opposite != n:
        raise ValueError('Pair counts do not sum to the common denominator')
    credit = Fraction(2 * match + ties, 2 * n)
    if abs(float(credit) - data[key + '_credit']) > 1e-15:
        raise ValueError('Published credit differs from counts')
    print(f'{key}: {credit} = {float(credit):.6%}')
