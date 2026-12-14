"""Summarize score-scale use on the same completed OpenMEVA cases."""
import argparse
from collections import Counter, defaultdict
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

FREEZE_SHA = 'a48b193c5c9d83e8700c515f300c99ad9254d6115f2775c6b901010afe8235d4'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('freeze', type=Path)
    args = parser.parse_args()
    raw = args.freeze.read_bytes()
    if hashlib.sha256(raw).hexdigest() != FREEZE_SHA:
        raise ValueError('Frozen predictions differ')
    data = json.loads(raw)
    cases = data['cases']
    if data['policy'] != 'openmeva_roc_prediction_freeze_v1' or data['completed'] != 25 or len(cases) != 25:
        raise ValueError('Unexpected completed study')
    identities = {(case['group_key_sha256'], case['model_label']) for case in cases}
    if len(identities) != len(cases) or any(case['state'] != 'completed' for case in cases):
        raise ValueError('Incomplete or duplicate case membership')
    direct = [row['direct'] for row in cases]
    if any(type(x) is not int or not 1 <= x <= 5 for x in direct) or Counter(direct)[1] != 16:
        raise ValueError('Unexpected direct-score inventory')
    matched = [row for row in cases if row['cwr'] is not None and row['direct'] is not None]
    if len(matched) != 23:
        raise ValueError('Unexpected scored intersection')
    groups = defaultdict(list)
    for row in matched:
        value = row['cwr']
        if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 100:
            raise ValueError('Invalid CWR score')
        groups[row['group_key_sha256']].append(row)
    if len(groups) != 5:
        raise ValueError('Unexpected group coverage')
    pairs = [pair for rows in groups.values() for pair in itertools.combinations(rows, 2)]
    def measure(key, low, high):
        vals = [row[key] for row in matched]
        scaled = [(x - low) / (high - low) for x in vals]
        return {'cases': len(vals), 'distinct_scores': len(set(vals)),
                'exact_floor': sum(x == low for x in vals),
                'exact_ceiling': sum(x == high for x in vals),
                'near_floor_10_percent': sum(x <= .1 for x in scaled),
                'near_ceiling_10_percent': sum(x >= .9 for x in scaled),
                'tied_within_opening_pairs': sum(a[key] == b[key] for a, b in pairs)}
    out = {'policy': 'openmeva_same_scored_cases_scale_v1',
           'prediction_freeze_sha256': FREEZE_SHA,
           'planned_cases': 25, 'completed_cases': 25, 'matched_numeric_cases': len(matched),
           'scored_openings': len(groups), 'within_opening_pairs_before_reference_filter': len(pairs),
           'cwr': measure('cwr', 0, 100), 'direct': measure('direct', 1, 5),
           'limits': ['Both distributions use the same scored cases; provisional CWR cases are excluded.',
                      'Pair ties here precede filtering reference ties and differ from the 38-pair alignment sample.',
                      'Existing frozen predictions and receipts are retained; no human reference or provider is read.',
                      'Small, selected development data do not establish accuracy, provider authenticity or independent confirmation.']}
    sys.stdout.buffer.write((json.dumps(out, indent=2, sort_keys=True, allow_nan=False) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
