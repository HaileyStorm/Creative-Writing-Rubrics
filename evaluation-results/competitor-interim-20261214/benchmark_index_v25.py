"""Add two completed clarity comparisons to the selected source-bound index."""
import argparse
import contextlib
from fractions import Fraction
from hashlib import sha256
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys

PINS = {
    'previous': 'c0c2002e13045db910f26f9cb0315f1993c3809c2575e2d5a9490ffec184c4f7',
    'plot': '7b2f5314f74f3081951c3f1cb51c3e81cda91b2968c54a09f532837f8c98e6f9',
    'shared_checker': '19cf48ec903c701b1f71abb9f40f0b9ccf5ddfdd0b0c390650fed5a70c056b06',
}

def checked(path, key):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[key]:
        raise ValueError(f'Changed source: {key}')
    return raw

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evaluation-root', type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    prior_path = root / 'competitor-interim-20261214/benchmark_index_v24.py'
    checked(prior_path, 'previous')
    prior = json.loads(subprocess.run([sys.executable, str(prior_path), '--evaluation-root', str(root)],
                                      check=True, capture_output=True).stdout)
    if prior['schema'] != 'cwr_selected_competitor_index_v24':
        raise ValueError('Prior index differs')
    plot = json.loads(checked(root/'hbq-plotguided-local-followup-20261216/aggregate.json', 'plot'))
    if (plot['planned_cases'], plot['usable_cases'], plot['planned_pairs'], plot['strict_common_pairs'],
            plot['reference_ties'], plot['missing_pairs'], plot['screen']) != (40, 40, 780, 674, 106, 0, 'failed'):
        raise ValueError('Plot-guided population differs')
    for name, row in plot['methods'].items():
        if sum(row[key] for key in ('agree', 'tie', 'oppose')) != 674:
            raise ValueError('Plot-guided partition differs: ' + name)
        expected = Fraction(2*row['agree'] + row['tie'], 2*674)
        if Fraction(row['credit_exact']) != expected or abs(row['credit'] - float(expected)) > 1e-12:
            raise ValueError('Plot-guided credit differs: ' + name)
    shared_path = root/'shared-character-hybrid-20261216/check_counts.py'
    checked(shared_path, 'shared_checker')
    with contextlib.redirect_stdout(io.StringIO()):
        shared = runpy.run_path(str(shared_path))['rows']
    methods = {}
    for name, (agree, tie, oppose, declared) in shared.items():
        exact = Fraction(2*agree + tie, 130)
        if agree + tie + oppose != 65 or exact != declared:
            raise ValueError('Shared-Character partition differs: ' + name)
        methods[name] = {'agree': agree, 'tie': tie, 'oppose': oppose,
                         'credit_exact': str(exact), 'credit': float(exact)}
    if set(methods) != {'direct', 'direct_then_full', 'direct_then_seven', 'direct_then_longer',
                        'full', 'seven', 'longer'}:
        raise ValueError('Shared-Character methods differ')
    result = {'schema': 'cwr_selected_competitor_index_v25', 'base_index_v24': prior,
              'plotguided_local_followup': {'source_sha256': PINS['plot'], 'values': plot},
              'shared_character_clarity_hybrids': {'source_sha256': PINS['shared_checker'],
                  'planned_cases': 12, 'planned_pairs': 66, 'strict_common_pairs': 65,
                  'reference_ties': 1, 'methods': methods,
                  'source': 'shared-character-hybrid-20261216/REPORT.md'},
              'scope': 'Selected source-bound comparisons; neither a complete benchmark nor a pooled leaderboard.',
              'limitations': 'Post-hoc development comparisons; see each report for shared-rater dependence, exposure and construct differences. The index does not authenticate private input joins or provider identity.'}
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)+'\n').encode())

if __name__ == '__main__':
    main()
