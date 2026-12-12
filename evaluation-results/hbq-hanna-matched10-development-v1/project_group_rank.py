"""Project aggregate group-rank results from the retained HANNA report."""
import argparse
import hashlib
import json
import math
from pathlib import Path

PIN = 'fce311fab7e91e0abf7377bd8b431268d14e9a56d57056e78556c4391860e26d'
DIMENSIONS = ('Coherence', 'Complexity', 'Empathy', 'Engagement', 'Relevance', 'Surprise')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError('Source aggregate differs')
    source = json.loads(raw)
    if (source['n_original_items'], source['n_completed'], source['n_numeric_prompt_groups']) != (12, 10, 7):
        raise ValueError('Cohort differs')
    if set(source['dimensions']) != set(DIMENSIONS):
        raise ValueError('Reference dimensions differ')
    results = {}
    for name in DIMENSIONS:
        row = source['dimensions'][name]['equal_weight_group_means']
        if row['n'] != 7:
            raise ValueError('Group denominator differs')
        values = {}
        for arm in ('cwr', 'compact'):
            value = row[arm + '_spearman']
            if type(value) not in (float, int) or not math.isfinite(value) or not -1 <= value <= 1:
                raise ValueError('Invalid rank association')
            values[arm] = round(value, 6)
        results[name] = values
    result = {
        'policy': 'hanna_matched10_group_rank_public_projection_v1',
        'source_aggregate_sha256': PIN,
        'planned_stories': 12, 'completed_stories': 10,
        'planned_prompt_groups': 8, 'completed_prompt_groups': 7,
        'reference_dimensions': 6,
        'spearman_on_group_mean_scores': results,
        'limits': [
            'Previously exposed development data; availability-selected with one entire prompt group missing.',
            'Seven group means are not seven independent raters, and shared stories and raters create dependencies.',
            'CWR and compact overall scores differ in framing and construct from each human reference dimension.',
            'Group-mean correlation is not within-prompt ranking and is distinct from item-level correlation or error.',
            'No causal, population, independent-confirmation, provider-authentication or promotion inference.',
        ],
    }
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
