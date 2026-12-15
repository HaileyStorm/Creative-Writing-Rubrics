"""Add the prospective CoheSentia follow-up to the selected comparison index."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

PINS = {
    'analysis-v1.json': '51734a655d157c72a89091d58aa176d9f2b1ae823955979ca5b36d6a2f538f9b',
    'independent-recount-v1.json': '11e8868f0a72299088970d220614c5e0dba83041231d87ada0071624ced58f1c',
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evaluation-root', type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    previous = json.loads(subprocess.run(
        [sys.executable, str(root / 'competitor-interim-20261214/benchmark_index_v16.py'),
         '--evaluation-root', str(root)], check=True, capture_output=True).stdout)
    if previous['schema'] != 'cwr_selected_competitor_index_v16':
        raise ValueError('Previous index differs')
    source = root / 'hbq-cohesentia-direct-tiebreak-20261215/prospective'
    data = {}
    for name, expected in PINS.items():
        raw = (source / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError('Source changed: ' + name)
        data[name] = json.loads(raw)
    report = data['analysis-v1.json']
    recount = data['independent-recount-v1.json']
    for reference in ('holistic', 'incremental'):
        a, b = report[reference], recount[reference]
        if (a['common_cases'], a['strict_pairs'], a['human_ties']) != (
                32, b['strict_pairs'], b['human_ties']):
            raise ValueError('Reference membership differs: ' + reference)
        for method, counts in b['counts'].items():
            observed = a['methods'][method]
            if any(observed[k] != counts[k] for k in ('correct', 'tie', 'opposite')):
                raise ValueError('Pair partition differs: ' + reference + '/' + method)
            n = sum(counts.values())
            credit = Fraction(2 * counts['correct'] + counts['tie'], 2 * n)
            if n != a['strict_pairs'] or abs(float(credit) - observed['credit']) > 1e-12:
                raise ValueError('Pair credit differs: ' + reference + '/' + method)
        if Fraction(b['candidate_minus_direct_exact']) != (
                Fraction(2*b['counts']['candidate']['correct'] + b['counts']['candidate']['tie'], 2*b['strict_pairs']) -
                Fraction(2*b['counts']['direct']['correct'] + b['counts']['direct']['tie'], 2*b['strict_pairs'])):
            raise ValueError('Exact candidate difference differs: ' + reference)
    if report['holistic']['screen'] != 'fail' or recount['holistic']['at_least_two_hundredths']:
        raise ValueError('Frozen primary screen differs')
    result = {'schema': 'cwr_selected_competitor_index_v17', 'base_index_v16': previous,
              'additional_sources': PINS, 'cohesentia_followup': report,
              'cohesentia_followup_independent_recount': recount,
              'scope': ('Selected comparisons, not a complete leaderboard; this follow-up shares '
                        'the earlier CoheSentia source and is not independent-source confirmation.')}
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())


if __name__ == '__main__':
    main()
