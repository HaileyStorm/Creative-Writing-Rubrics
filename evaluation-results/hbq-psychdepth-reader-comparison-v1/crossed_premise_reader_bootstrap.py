"""Conditional paired bootstrap of a 10-premise by 5-reader contrast grid."""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import random

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('contrast_grid', type=Path, help='JSON array of ten arrays of five rational strings')
    args = parser.parse_args()
    raw = json.loads(args.contrast_grid.read_bytes())
    if not isinstance(raw,list) or len(raw)!=10 or any(not isinstance(row,list) or len(row)!=5 for row in raw):
        raise ValueError('Expected ten premises with five readers each')
    if any(not isinstance(value,str) for row in raw for value in row):
        raise ValueError('Contrasts must be rational strings')
    matrix = [[Fraction(x) for x in row] for row in raw]
    if any(not -1 <= value <= 1 for row in matrix for value in row):
        raise ValueError('Agreement credit contrasts must be in [-1, 1]')
    point = sum((x for row in matrix for x in row),Fraction())/50
    randomizer = random.Random(20261210)
    draws=[]
    for _ in range(20000):
        groups=[randomizer.randrange(10) for _ in range(10)]
        readers=[randomizer.randrange(5) for _ in range(5)]
        draws.append(sum(float(matrix[g][r]) for g in groups for r in readers)/50)
    draws.sort()
    print(json.dumps({'point':float(point),'draws':len(draws),'seed':20261210,
        'lower_2_5':draws[math.ceil(len(draws)*0.025)-1],
        'upper_97_5':draws[math.ceil(len(draws)*0.975)-1],
        'fraction_nonpositive':sum(x<=0 for x in draws)/len(draws)},sort_keys=True,indent=2))
if __name__ == '__main__':
    main()