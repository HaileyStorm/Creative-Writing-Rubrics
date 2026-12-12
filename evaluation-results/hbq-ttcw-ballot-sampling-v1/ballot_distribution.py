"""Exact direction distribution when sampling one of three ballots per cell."""
from collections import Counter
from fractions import Fraction


def pair_direction(left, right):
    if len(left) != len(right) or not left:
        raise ValueError('Both stories need the same nonempty criteria')
    distribution = Counter({0: 1})
    for a, b in zip(left, right):
        if type(a) is not int or type(b) is not int or not 0 <= a <= 3 or not 0 <= b <= 3:
            raise ValueError('Each count must be an integer from 0 to 3')
        # Ordered choices of the two saved ballot slots, out of 3*3 choices.
        step = {-1: (3 - a) * b, 0: a * b + (3 - a) * (3 - b), 1: a * (3 - b)}
        nxt = Counter()
        for current, count in distribution.items():
            for delta, ways in step.items():
                nxt[current + delta] += count * ways
        distribution = nxt
    total = 9 ** len(left)
    if sum(distribution.values()) != total:
        raise ValueError('Convolution mass differs')
    return {direction: Fraction(sum(n for d, n in distribution.items() if (d > 0) - (d < 0) == direction), total)
            for direction in (-1, 0, 1)}


def expected_credit(prediction, probabilities):
    if prediction not in (-1, 0, 1):
        raise ValueError('Unexpected prediction direction')
    if prediction == 0:
        return Fraction(1, 2)
    return probabilities[prediction] + probabilities[0] / 2
