"""Extend the selected comparison index with further matched studies."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SOURCES = {
    'shared_character': 'shared-character-matched-development-v1/aggregate.json',
    'shared_clarity': 'shared-character-clarity-development-v1/aggregate.json',
    'shared_distribution': 'shared-character-score-distributions-v1/aggregate.json',
    'shared_sensitivity': 'shared-character-sensitivity-v1/aggregate.json',
    'idest': 'idest-comprehensibility-development-v1/aggregate-counts.json',
    'idest_confidence': 'idest-confidence-probability-exploration-v1/aggregate.json',
    'idest_bounds': 'idest-missing-case-bounds-v1/aggregate.json',
    'ttcw_distance': 'hbq-ttcw-saved-distance-v1/aggregate.json',
    'ttcw_repeats': 'hbq-sol-ttcw-selected-repeats-20261026/aggregates.json',
    'deepspeare_image': 'deepspeare-flat-expert-development-v1/image-domain-development-v1/aggregate.json',
    'sigma_mechanics': 'hbq-sigma-mechanics-grammar-v1/aggregate.json',
    'openmeva_matched_scales': 'competitor-interim-20261214/openmeva_matched_scales.json',
}


def load(root, relative):
    raw = (root / relative).read_bytes()
    return {'source': relative, 'sha256': hashlib.sha256(raw).hexdigest(), 'values': json.loads(raw)}


def pair_credit(count, opposite='opposes'):
    matches, ties, losses = count['matches'], count['ties'], count[opposite]
    if any(type(x) is not int or x < 0 for x in (matches, ties, losses)):
        raise ValueError('Invalid pair counts')
    denominator = matches + ties + losses
    if not denominator:
        raise ValueError('No evaluated pairs')
    return Fraction(2 * matches + ties, 2 * denominator)


def encoded(value):
    return {'exact': str(value), 'decimal': float(value)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation-root', type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    prev = root / 'competitor-interim-20261214/benchmark_index_v3.py'
    previous = json.loads(subprocess.run([sys.executable, str(prev), '--evaluation-root', str(root)],
                                         check=True, capture_output=True).stdout)
    if previous['schema'] != 'cwr_selected_competitor_index_v3':
        raise ValueError('Unexpected predecessor schema')
    sources = {name: load(root, path) for name, path in SOURCES.items()}
    shared = sources['shared_character']['values']['axes']['interestingness']
    ide = sources['idest']['values']
    shared_credits = {name: pair_credit(count) for name, count in shared['outcomes'].items()}
    ide_credits = {name: pair_credit(count, 'opposite') for name, count in ide['methods'].items()}
    heuristic = sources['idest_confidence']['values']
    hcounts = heuristic['counts']
    confidence_credit = Fraction(2 * hcounts['heuristic_match'] + hcounts['heuristic_tie'], 2 * hcounts['strict_reference_pairs'])
    if hcounts['strict_reference_pairs'] != 251 or abs(float(confidence_credit) - heuristic['heuristic_credit']) > 1e-12:
        raise ValueError('IDEST confidence comparison differs')
    if shared['common'] != 63 or ide['counts']['common_cases'] != 23:
        raise ValueError('Unexpected comparison scope')
    if any(sum(x[k] for k in ('matches', 'ties', 'opposite')) != 251 for x in ide['methods'].values()):
        raise ValueError('IDEST pair denominators differ')
    clarity = sources['shared_clarity']['values']
    clarity_credits = {name: Fraction(value) for name, value in clarity['half_credit_agreement'].items()}
    rows = {
        'shared_character_interestingness': {'common_cases': 12, 'planned_pairs': shared['planned'],
            'strict_common_pairs': shared['common'], 'reference_ties': shared['reference_tie'],
            'credits': {k: encoded(v) for k, v in shared_credits.items()},
            'cwr_minus_direct': encoded(shared_credits['cwr'] - shared_credits['direct']),
            'cwr_minus_words': encoded(shared_credits['cwr'] - shared_credits['words'])},
        'shared_character_clarity': {'common_cases': clarity['cases'], 'planned_pairs': clarity['planned_pairs'],
            'strict_common_pairs': clarity['common_strict_pairs'], 'reference_ties': clarity['reference_ties'],
            'credits': {k: encoded(v) for k, v in clarity_credits.items()},
            'confidence_minus_direct': encoded(clarity_credits['seven_leaf_confidence_heuristic'] - clarity_credits['direct_judge'])},
        'idest_comprehensibility': {'common_cases': ide['counts']['common_cases'], 'planned_cases': ide['counts']['planned_cases'],
            'strict_common_pairs': 251, 'reference_ties': ide['counts']['reference_ties'],
            'credits': {k: encoded(v) for k, v in ide_credits.items()},
            'cwr_minus_direct': encoded(ide_credits['cwr'] - ide_credits['direct']),
            'cwr_minus_inverse_length': encoded(ide_credits['cwr'] - ide_credits['inverse_length']),
            'posthoc_confidence_credit': encoded(confidence_credit),
            'confidence_minus_direct': encoded(confidence_credit - ide_credits['direct'])},
    }
    output = {'schema': 'cwr_selected_competitor_index_v4', 'base_index_v3': previous,
              'additional_sources': sources, 'recomputed_rows': rows,
              'scope': 'Selected dependent development cohorts; differing populations, methods and measures are not a pooled leaderboard.',
              'limits': 'Hashes bind published aggregate bytes only. Missing outcomes are not zero; source reports retain exposure, human-reference, construct and provider limits.'}
    sys.stdout.buffer.write((json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
