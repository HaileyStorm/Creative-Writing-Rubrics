"""Add the source-bound matched Stories in the Wild comparison to index v18."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SOURCE_SHA256 = '69bc400d5afdac9af857d631cda19be946a2dd8ec469594de29904af6445558b'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evaluation-root', type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    previous = json.loads(subprocess.run(
        [sys.executable, str(root / 'competitor-interim-20261214/benchmark_index_v18.py'),
         '--evaluation-root', str(root)], check=True, capture_output=True).stdout)
    if previous['schema'] != 'cwr_selected_competitor_index_v18':
        raise ValueError('Previous index differs')
    raw = (root / 'hbq-sitw-reader-pilot-v1/effect-domain-v1.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError('Stories in the Wild aggregate changed')
    source = json.loads(raw)
    if (source['policy'], source['planned_cases'], source['common_scored_cases']) != (
            'sitw_effect_domain_development_v1', 18, 17):
        raise ValueError('Study identity or coverage differs')
    expected_pairs = {'liking': 20, 'coherence': 19, 'creativity': 21, 'grammaticality': 18}
    axes = {}
    for name, n in expected_pairs.items():
        item = source['axes'][name]
        for result in item['methods'].values():
            if sum(result[k] for k in ('correct', 'opposite', 'tie')) != n:
                raise ValueError('Pair partition differs')
        axes[name] = {'strict_pairs': n, 'planned_within_prompt_pairs': 25,
                      'groups': item['groups'], 'methods': item['methods'],
                      'effect_minus': item['effect_minus'],
                      'effect_minus_group_bootstrap_95': item['effect_minus_group_bootstrap_95']}
    result = {
        'schema': 'cwr_selected_competitor_index_v19',
        'base_index_v18': previous,
        'stories_in_the_wild_effect_domain': {
            'source_sha256': SOURCE_SHA256, 'planned_stories': 18,
            'common_scored_stories': 17, 'axes': axes, 'scope': source['limits']},
    }
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())


if __name__ == '__main__':
    main()
