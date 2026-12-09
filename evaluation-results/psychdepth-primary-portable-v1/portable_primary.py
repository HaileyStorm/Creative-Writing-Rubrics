"""Compute the fixed PsychDepth panel's primary aggregate from JSON on stdin.

Input stories carry only IDs, premise IDs, two scores and five ordered reader
vectors; output contains aggregates only. Inputs must already be admitted and
matched to the frozen study. This program does not authenticate their origin.
"""
from fractions import Fraction
from itertools import combinations
import json
import sys

SIZES = {'0': 6, '2': 7, '3': 6, '4': 5, '5': 7,
         '6': 6, '7': 6, '8': 7, '11': 5, '12': 6}


def score(value, lower, upper):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError('Scores must be exact strings, integers, or null')
    result = Fraction(value)
    if not lower <= result <= upper:
        raise ValueError('Score outside its declared range')
    return result


def composite(cells):
    if not isinstance(cells, list) or len(cells) != 5:
        raise ValueError('Each reader must have five quality cells')
    if any(value is not None and (type(value) is not int or not 1 <= value <= 5)
           for value in cells):
        raise ValueError('Quality cells must be integers 1–5 or null')
    return None if None in cells else Fraction(sum(cells), 5)


def credit(a, b, x, y):
    if None in (a, b, x, y):
        return None
    return Fraction(1 + ((a > b) - (a < b)) * ((x > y) - (x < y)), 2)


def as_json(value):
    return None if value is None else {'numerator': value.numerator, 'denominator': value.denominator}


def calculate(stories):
    if not isinstance(stories, list) or len(stories) != 61:
        raise ValueError('The frozen panel requires 61 stories')
    groups = {key: [] for key in SIZES}
    seen = set()
    for row in stories:
        if not isinstance(row, dict) or set(row) != {'id', 'premise', 'cwr', 'pds', 'readers'}:
            raise ValueError('Each story requires exactly the documented fields')
        sid, premise, readers = row['id'], row['premise'], row['readers']
        if not isinstance(sid, str) or not sid or sid in seen or premise not in groups:
            raise ValueError('Story ID or premise is invalid')
        if not isinstance(readers, list) or len(readers) != 5:
            raise ValueError('Five consistently ordered reader vectors are required')
        seen.add(sid)
        groups[premise].append((sid, score(row['pds'], 1, 5), score(row['cwr'], 0, 100),
                                [composite(cells) for cells in readers]))
    if any(len(groups[key]) != size for key, size in SIZES.items()):
        raise ValueError('Premise sizes differ from the frozen panel')

    low = high = Fraction()
    conditional = []
    planned = common = 0
    arm = {key: {'lower': Fraction(), 'upper': Fraction(), 'known': 0} for key in ('pds', 'cwr')}
    for premise in sorted(groups, key=int):
        slots = []
        for a, b in combinations(sorted(groups[premise], key=lambda item: item[0]), 2):
            for i in range(5):
                slots.append((credit(a[1], b[1], a[3][i], b[3][i]),
                              credit(a[2], b[2], a[3][i], b[3][i])))
        size = len(slots)
        known = [p - c for p, c in slots if p is not None and c is not None]
        if known:
            conditional.append(sum(known, Fraction()) / len(known))
        planned += size
        common += len(known)
        low += sum((p-c if p is not None and c is not None else -c if p is None and c is not None else p-1 if p is not None else -1 for p, c in slots), Fraction()) / size
        high += sum((p-c if p is not None and c is not None else 1-c if p is None and c is not None else p if p is not None else 1 for p, c in slots), Fraction()) / size
        for index, name in enumerate(('pds', 'cwr')):
            values = [item[index] for item in slots if item[index] is not None]
            arm[name]['known'] += len(values)
            arm[name]['lower'] += sum(values, Fraction()) / size
            arm[name]['upper'] += (sum(values, Fraction()) + size - len(values)) / size
    if planned != 790:
        raise ValueError('Pair-reader geometry differs')
    low, high = low / 10, high / 10
    for item in arm.values():
        item['lower'] = as_json(item['lower'] / 10)
        item['upper'] = as_json(item['upper'] / 10)
    return {'schema': 'psychdepth_portable_primary_v1', 'planned_slots': planned,
            'common_known_slots': common, 'represented_premises': len(conditional),
            'full_point': as_json(low) if common == planned else None,
            'conditional_equal_premise_delta': as_json(sum(conditional, Fraction()) / len(conditional)) if conditional else None,
            'outer_lower': as_json(low), 'outer_upper': as_json(high), 'arms': arm,
            'note': 'Completion bounds are not confidence intervals; input provenance and reader ordering are caller responsibilities.'}


def main():
    data = json.load(sys.stdin)
    if not isinstance(data, dict) or set(data) != {'stories'}:
        raise ValueError('Input must contain only stories')
    print(json.dumps(calculate(data['stories']), sort_keys=True, separators=(',', ':'), allow_nan=False))


if __name__ == '__main__':
    main()
