"""Extend the selected benchmark with all saved Shared-Character axes and Sigma models."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SOURCES = {
    'shared': 'shared-character-matched-development-v1/aggregate.json',
    'sigma': 'hbq-sigma-human-passages-v1/aggregate.json',
}

def exact(value):
    return {'exact': str(value), 'decimal': float(value)}

def read(root, relative):
    raw = (root / relative).read_bytes()
    return {'source': relative, 'sha256': hashlib.sha256(raw).hexdigest(), 'values': json.loads(raw)}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evaluation-root', required=True, type=Path)
    root = parser.parse_args().evaluation_root.resolve()
    prior = json.loads(subprocess.run([sys.executable, str(root / 'competitor-interim-20261214/benchmark_index_v6.py'),
                                      '--evaluation-root', str(root)], check=True, capture_output=True).stdout)
    if prior['schema'] != 'cwr_selected_competitor_index_v6':
        raise ValueError('Unexpected earlier index')
    sources = {key: read(root, path) for key, path in SOURCES.items()}
    shared = sources['shared']['values']
    if (shared['planned_cases'], shared['completed_cases']) != (12, 12):
        raise ValueError('Shared-Character case count changed')
    axes = {}
    for name, axis in shared['axes'].items():
        n = axis['strict_reference']
        if axis['planned'] != 66 or axis['common'] != n or n + axis['reference_tie'] != 66:
            raise ValueError('Shared-Character pair count differs')
        methods = {}
        for method, count in axis['outcomes'].items():
            if sum(count[k] for k in ('matches', 'opposes', 'ties')) != n:
                raise ValueError('Shared-Character pair partition differs')
            value = Fraction(2 * count['matches'] + count['ties'], 2 * n)
            if value != Fraction(axis['pair_credit'][method]['exact']):
                raise ValueError('Shared-Character credit differs')
            methods[method] = {'credit': exact(value), 'counts': count}
        axes[name] = {'planned_pairs': 66, 'strict_reference_pairs': n,
                      'reference_ties': axis['reference_tie'], 'methods': methods,
                      'missing_prediction': axis['missing_prediction'], 'missing_reference': axis['missing_reference']}
    if set(axes) != {'clarity','consistency','fluency','interestingness','meaning','storyness'}:
        raise ValueError('Unexpected reader dimensions')
    sigma = sources['sigma']['values']
    if (sigma['planned_cases'], sigma['completed_cases']) != (25, 25):
        raise ValueError('Sigma case count changed')
    sigma_rows = {}
    for name, dim in sigma['matched_dimensions'].items():
        if dim['matched_slots'] != 250 or dim['groups_with_matched_slots'] != 5:
            raise ValueError('Sigma scope differs')
        for counts in dim['methods'].values():
            if sum(counts[k] for k in ('agreement','either_tie','opposition')) != dim['matched_slots']:
                raise ValueError('Sigma slot partition differs')
        models = sigma['saved_source_models_secondary'].get(name, {})
        for saved in models.values():
            if (saved['matched_slots'], saved['groups_with_matched_slots']) != (250, 5):
                raise ValueError('Sigma source model scope differs')
            for method in ('cwr','direct'):
                if abs(saved['equal_prompt_mean_credit'][method] - dim['methods'][method]['equal_prompt_mean_credit']) > 1e-12:
                    raise ValueError('Sigma source model baseline differs')
        sigma_rows[name] = {'matched_slots': dim['matched_slots'],
                            'planned_passage_pairs': dim['planned_passage_pairs'],
                            'groups': dim['groups_with_matched_slots'],
                            'human_ties_included': dim['exclusions_and_human_ties']['human_tie_included'],
                            'methods': dim['methods'], 'source_models': models}
    output = {'schema': 'cwr_selected_competitor_index_v7', 'base_index_v6': prior,
              'additional_sources': sources,
              'recomputed_rows': {'shared_character_all_axes': {'cases':12, 'axes':axes},
                                  'sigma_all_dimensions_and_saved_models': {'cases':25, 'dimensions':sigma_rows}},
              'scope': 'Selected matched comparisons, not a pooled leaderboard or complete benchmark.',
              'limits': 'Source hashes bind public aggregate bytes; original input joins and provider histories are not reproduced. Shared-Character pairs reuse selected stories and differ by reader construct. Sigma source-model names are dataset labels with unauthenticated exact model inputs; reviewer-label linkage across passages is unverified. CWR leaves and reader dimensions differ. See source reports for other limits.'}
    sys.stdout.buffer.write((json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())

if __name__ == '__main__':
    main()
