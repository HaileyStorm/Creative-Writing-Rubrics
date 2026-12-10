"""Enumerate a ten-premise equal-weight percentile bootstrap exactly.

Supply a JSON array of ten exact rational strings, one difference per premise.
The values are not included in this public report. The input must already
represent the desired available-pair estimand; this program does not join
ratings, establish provenance, or repair missing data.
"""
import argparse
from collections import Counter
from fractions import Fraction
import itertools
import json
import math
from pathlib import Path


def bootstrap(values):
    if len(values) != 10 or any(type(x) is not str for x in values):
        raise ValueError('Expected ten rational strings')
    points = [Fraction(value) for value in values]
    if any(not -1 <= value <= 1 for value in points):
        raise ValueError('Credit differences must be between -1 and 1')
    scale = math.lcm(*(value.denominator for value in points))
    scaled = [int(value * scale) for value in points]
    factorials = [math.factorial(i) for i in range(11)]
    distribution = Counter()
    for draw in itertools.combinations_with_replacement(range(10), 10):
        counts = Counter(draw)
        multiplicity = factorials[10]
        for n in counts.values():
            multiplicity //= factorials[n]
        distribution[sum(scaled[index] for index in draw)] += multiplicity
    total = 10 ** 10
    if sum(distribution.values()) != total:
        raise ValueError('Unexpected resample weight')
    observed = sum(points, Fraction()) / 10
    if sum(Fraction(k, 10 * scale) * v for k, v in distribution.items()) / total != observed:
        raise ValueError('Resample mean differs from observed mean')

    def quantile(target):
        cumulative = 0
        for value, count in sorted(distribution.items()):
            cumulative += count
            if Fraction(cumulative, total) >= target:
                return Fraction(value, 10 * scale)
        raise ValueError('Quantile not reached')

    interval = [quantile(Fraction(25, 1000)), quantile(Fraction(975, 1000))]
    nonpositive = sum(count for value, count in distribution.items() if value <= 0)
    return {'observed_equal_premise_contrast': float(observed),
            'percentile_interval_2_5_97_5': [float(value) for value in interval],
            'resample_probability_nonpositive': nonpositive / total,
            'ordered_bootstrap_samples': total}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('premise_differences_json', type=Path)
    args = parser.parse_args()
    values = json.loads(args.premise_differences_json.read_text(encoding='utf-8'))
    if type(values) is not list:
        raise ValueError('Expected a JSON array')
    print(json.dumps(bootstrap(values), indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
