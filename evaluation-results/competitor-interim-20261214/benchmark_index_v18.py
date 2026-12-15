"""Add the selected same-story CWR and TTCW repeat results to index v17."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

PINS = {
    'aggregate.json': '9a5aff14e1e1dd51ab0be912aea6552cde037719ac108e8ec1f86d993e9f0e9c',
    'aggregate-ttcw.json': 'd50c0dc2d63a162a515c19778ba462880f647d13cca4e9e0750fef72aea807c6',
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evaluation-root', type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    previous = json.loads(subprocess.run(
        [sys.executable, str(root / 'competitor-interim-20261214/benchmark_index_v17.py'),
         '--evaluation-root', str(root)], check=True, capture_output=True).stdout)
    if previous['schema'] != 'cwr_selected_competitor_index_v17':
        raise ValueError('Previous index differs')
    source = root / 'hbq-p2-repeatability-pooled-20261115'
    data = {}
    for name, digest in PINS.items():
        raw = (source / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError('Source changed: ' + name)
        data[name] = json.loads(raw)
    cwr, ttcw = data['aggregate.json'], data['aggregate-ttcw.json']
    if (cwr['story_count'], cwr['cycles_per_story'], cwr['leaves_per_story'],
        cwr['observed_agreements'], cwr['observed_leaf_pairs'], cwr['unobserved_leaf_pairs'],
        ttcw['stories'], ttcw['cycles'], ttcw['tests_per_bank'],
        ttcw['cross_arm_matching_source_stories']) != (3, 3, 178, 1480, 1554, 48, 3, 3, 14, 3):
        raise ValueError('Study scope or counts differ')
    groups = ttcw['groups']
    if (groups['pooled']['agreements'], groups['pooled']['pairs']) != (124, 126):
        raise ValueError('TTCW agreement differs')
    if any(sum(groups[k][field] for k in ('0-1', '0-2', '1-2')) != groups['pooled'][field]
           for field in ('agreements', 'pairs')):
        raise ValueError('TTCW cycle partition differs')
    output = {
        'schema': 'cwr_selected_competitor_index_v18',
        'base_index_v17': previous,
        'additional_sources': PINS,
        'same_story_repeatability': {
            'stories': 3,
            'cycles': 3,
            'cwr': {'agreements': 1480, 'observed_pairs': 1554,
                    'planned_pairs': 1602, 'both_cannot_assess': 6,
                    'agreement_exact': str(Fraction(1480, 1554)),
                    'later_cycle_agreements': 511, 'later_cycle_pairs': 534},
            'ttcw14': {'agreements': 124, 'observed_pairs': 126,
                       'agreement_exact': str(Fraction(124, 126)),
                       'accepted_banks': ttcw['accepted_banks'],
                       'score_summary': ttcw['score_summary']},
        },
        'scope': ('Three selected source-matched stories; distinct questions, prompts and '
                  'scales. Pair comparisons reuse outputs. Agreement percentages are '
                  'not a fair instrument-reliability ranking or human validation.'),
    }
    sys.stdout.buffer.write((json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())


if __name__ == '__main__':
    main()
