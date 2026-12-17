"""Project an existing private result to aggregate-only public evidence."""
import argparse
import hashlib
import json
from pathlib import Path

SOURCE_SHA256 = '2cde94ca0516b275d5cb95f7d31d837e6a70c5e50742f51cbb4f7e23e74429f0'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    data = args.source.read_bytes()
    if hashlib.sha256(data).hexdigest() != SOURCE_SHA256:
        raise ValueError('unexpected retained source')
    source = json.loads(data)
    bounds = source['result']['bounds']
    if (bounds['known_scores'], bounds['missing_scalar_scores'], bounds['distinct_coherent_weak_orders']) != (28, 2, 3307):
        raise ValueError('unexpected cohort')
    axes = {}
    for axis in ('well_written', 'enjoyed'):
        item = bounds['axes'][axis]
        axes[axis] = {
            'cwr_rho_range': [item['hbq_rho_minimum']['rho_approximation'], item['hbq_rho_maximum']['rho_approximation']],
            'oregon_rho': item['oregon']['rho_approximation'],
            'cwr_minus_oregon_rho_range': item['hbq_minus_oregon_rho_approximate_range'],
            'cwr_minus_oregon_pair_credit_range_exact': item['hbq_minus_oregon_mean_credit_exact_range'],
            'strict_reference_pairs': item['strict_reference_pairs'],
            'reference_ties': item['reference_ties'],
            'rho_sign': item['rho_contrast_exact_sign_class'],
            'credit_sign': item['credit_contrast_exact_sign_class'],
        }
    result = {'source_sha256': SOURCE_SHA256, 'planned_stories': 30, 'known_cwr_scores': 28,
              'missing_cwr_scores': 2, 'weak_orders': 3307, 'axes': axes,
              'canonical_completion_attainability_proved': False,
              'original_frozen_dispositions_changed': False}
    output = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()
    with args.output.open('xb') as file:
        file.write(output)

if __name__ == '__main__':
    main()
