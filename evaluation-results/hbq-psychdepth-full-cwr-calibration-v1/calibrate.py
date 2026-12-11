"""Descriptive leave-one-group-out calibration of 0–100 scores.

Input is a JSON object with a `rows` array. Each row has a unique string `id`,
a string `group`, a 0–100 `score`, and a reference `target` in the supplied
range. Numbers can be JSON numbers or exact fraction strings. Use only data
whose reference exposure and grouping are appropriate for the analysis.
"""
import argparse
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path


def number(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, Decimal)):
        raise ValueError('Expected a finite number or exact fraction string')
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError('Invalid number') from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--target-min', default='1')
    parser.add_argument('--target-max', default='5')
    args = parser.parse_args()
    low, high = number(args.target_min), number(args.target_max)
    if low >= high:
        raise ValueError('Target range must be increasing')
    source = json.loads(args.input.read_text(encoding='utf-8'), parse_float=Decimal,
                        parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Nonfinite input')))
    rows = source['rows']
    if not isinstance(rows, list):
        raise ValueError('rows must be a list')
    groups, ids = defaultdict(list), set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'id', 'group', 'score', 'target'}:
            raise ValueError('Each row needs exactly id, group, score and target')
        if not isinstance(row['id'], str) or not row['id'] or row['id'] in ids or not isinstance(row['group'], str) or not row['group']:
            raise ValueError('IDs must be unique nonempty strings and groups nonempty strings')
        ids.add(row['id'])
        x, y = number(row['score']), number(row['target'])
        if not 0 <= x <= 100 or not low <= y <= high:
            raise ValueError('Score or target outside declared range')
        groups[row['group']].append((x, y))
    if len(groups) < 2:
        raise ValueError('At least two groups are required')
    names = ('fitted', 'train_mean', 'fixed_linear', 'fixed_midpoint')
    errors = {name: [] for name in names}
    squared = {name: [] for name in names}
    pairs = {name: {'credits': Fraction(), 'prediction_ties': 0} for name in names}
    fitted_values, comparisons = [], []
    zero_slopes = 0
    for held, held_rows in groups.items():
        training = [items for name, items in groups.items() if name != held]
        weighted = [(item, Fraction(1, len(training) * len(items))) for items in training for item in items]
        xbar = sum((w * item[0] for item, w in weighted), Fraction())
        ybar = sum((w * item[1] for item, w in weighted), Fraction())
        var = sum((w * (item[0] - xbar) ** 2 for item, w in weighted), Fraction())
        cov = sum((w * (item[0] - xbar) * (item[1] - ybar) for item, w in weighted), Fraction())
        slope = max(Fraction(), cov / var) if var else Fraction()
        zero_slopes += slope == 0
        intercept = ybar - slope * xbar
        predictions = {
            'fitted': [max(low, min(high, intercept + slope * x)) for x, _ in held_rows],
            'train_mean': [ybar for _ in held_rows],
            'fixed_linear': [low + (high - low) * x / 100 for x, _ in held_rows],
            'fixed_midpoint': [(low + high) / 2 for _ in held_rows],
        }
        fitted_values.extend(predictions['fitted'])
        for name in names:
            differences = [pred - row[1] for pred, row in zip(predictions[name], held_rows)]
            errors[name].append(sum(map(abs, differences), Fraction()) / len(held_rows))
            squared[name].append(sum((v * v for v in differences), Fraction()) / len(held_rows))
            for i, j in combinations(range(len(held_rows)), 2):
                true = held_rows[i][1] - held_rows[j][1]
                pred = predictions[name][i] - predictions[name][j]
                pairs[name]['prediction_ties'] += not pred
                pairs[name]['credits'] += Fraction(1, 2) if not true or not pred else int((true > 0) == (pred > 0))
        comparisons.append(errors['fitted'][-1] - errors['train_mean'][-1])
    n = len(groups)
    result = {
        'schema': 'group_heldout_affine_calibration_v1', 'stories': len(rows), 'groups': n,
        'within_group_pairs': sum(len(items) * (len(items) - 1) // 2 for items in groups.values()),
        'equal_group_mae': {key: float(sum(values, Fraction()) / n) for key, values in errors.items()},
        'equal_group_mse': {key: float(sum(values, Fraction()) / n) for key, values in squared.items()},
        'fitted_vs_train_mean_groups': {'wins': sum(v < 0 for v in comparisons), 'ties': sum(v == 0 for v in comparisons), 'losses': sum(v > 0 for v in comparisons)},
        'pairwise': {key: {'credits': float(value['credits']), 'prediction_ties': value['prediction_ties']} for key, value in pairs.items()},
        'zero_slope_folds': zero_slopes,
        'fitted_exact_endpoints': {'low': sum(v == low for v in fitted_values), 'high': sum(v == high for v in fitted_values)},
        'limitations': 'Held-out groups may share readers, sources or prior exposure; input provenance, validity and independence are not authenticated.',
    }
    with args.output.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, indent=2, sort_keys=True, allow_nan=False)
        f.write('\n')


if __name__ == '__main__':
    main()
