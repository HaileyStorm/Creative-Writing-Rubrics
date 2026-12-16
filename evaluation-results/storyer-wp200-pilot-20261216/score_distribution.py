"""Aggregate matched StoryER predictions; no story or individual score is emitted."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

FREEZE = 'f4a9cfe0d6dbc754cbf91b3966be444bc995381bc985da6d6850756f318a8941'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('freeze', type=Path)
    args = parser.parse_args()
    raw = args.freeze.read_bytes()
    if sha256(raw).hexdigest() != FREEZE:
        raise ValueError('Frozen prediction bytes differ')
    data = json.loads(raw)
    rows = [r for r in data['cases'] if r['state'] == 'completed']
    if (data['planned'], data['completed'], len(rows)) != (12, 11, 11):
        raise ValueError('Unexpected matched coverage')
    result = {}
    for name, low, high in [('cwr', 0, 100), ('direct', 1, 5)]:
        scores = [r[name] for r in rows]
        if any(type(x) not in (int, float) or not low <= x <= high for x in scores):
            raise ValueError('Invalid matched score')
        threshold = (high - low) * .05
        result[name] = {'scale': [low, high], 'n': len(scores), 'distinct': len(set(scores)),
                        'exact_floor': sum(x == low for x in scores),
                        'exact_ceiling': sum(x == high for x in scores),
                        'within_5_percent_floor': sum(x <= low + threshold for x in scores),
                        'within_5_percent_ceiling': sum(x >= high - threshold for x in scores),
                        'tied_pairs_all_55': sum(a == b for a, b in combinations(scores, 2))}
    result['direct']['score_counts'] = {str(k): v for k, v in sorted(Counter(r['direct'] for r in rows).items())}
    output = {'policy': 'storyer_matched_score_distribution_v1', 'freeze_sha256': FREEZE,
              'planned': 12, 'matched': 11, 'scales': result,
              'limitations': 'Same selected development sample, not calibrated quality, population saturation, or independent confirmation. Near-endpoint thresholds are inclusive. The direct scale is discrete; word count has no fixed scale endpoints. Pair ties include reference ties.'}
    print(json.dumps(output, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
