"""Add the plot-guided plausibility transfer test to the selected index."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

PINS = {
 'hbq-plotguided-plausibility-20261215/aggregate.json': '473ed0c529cd55979152c6e73fa63721493cf0f6059c2d0cfa03e9fdff08c411',
 'hbq-plotguided-plausibility-20261215/independent-recount.json': '37387c17bbd479b00d22ddcbf50524dbe8183bbbd85fd47178df5575cde078e8',
}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evaluation-root', required=True, type=Path)
    root = parser.parse_args().evaluation_root.resolve()
    previous = json.loads(subprocess.run([sys.executable, str(root/'competitor-interim-20261214/benchmark_index_v13.py'), '--evaluation-root', str(root)], check=True, capture_output=True).stdout)
    if previous['schema'] != 'cwr_selected_competitor_index_v13': raise ValueError('Previous index differs')
    source = {}
    for name, pin in PINS.items():
        raw = (root/name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != pin: raise ValueError('Source changed: '+name)
        source[name] = json.loads(raw)
    a = source['hbq-plotguided-plausibility-20261215/aggregate.json']
    r = source['hbq-plotguided-plausibility-20261215/independent-recount.json']
    x = a['author_model_common_subset']
    if x['matched_cases'] != r['cases'] or x['strict_reference_pairs'] != r['strict_pairs'] or x['reference_ties'] != r['human_ties'] or x['all_pairs'] != r['cases']*(r['cases']-1)//2 or x['strict_reference_pairs']+x['reference_ties'] != x['all_pairs']:
        raise ValueError('Matched population differs')
    for method, values in r['methods'].items():
        counts = values['counts']; n = x['strict_reference_pairs']
        if any(x['counts'][method].get(k, 0) != counts[k] for k in ('correct','tie','wrong')) or sum(counts.values()) != n:
            raise ValueError('Pair partition differs: '+method)
        if abs(float(Fraction(2*counts['correct']+counts['tie'],2*n))-x['pair_credit'][method]) > 1e-12 or abs(values['spearman']-x['spearman'][method]) > 1e-12:
            raise ValueError('Pair credit or correlation differs: '+method)
    result = {'schema':'cwr_selected_competitor_index_v14', 'base_index_v13':previous,
              'additional_sources':{name:{'sha256':pin} for name,pin in PINS.items()},
              'plotguided_plausibility':a,
              'scope':'Selected source-bound comparisons, not a pooled or complete benchmark; source-specific plausibility is not overall literary quality.'}
    sys.stdout.buffer.write((json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
if __name__ == '__main__': main()
