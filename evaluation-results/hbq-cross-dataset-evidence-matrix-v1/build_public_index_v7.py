"""Extend the selected public index with the Stories in the Wild reader pilot."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

DEFAULT_ROOT = Path(__file__).resolve().parent.parent


def source(root, path, policy):
    raw = (root / path).read_bytes()
    value = json.loads(raw)
    if value.get('policy') != policy:
        raise ValueError('Unexpected policy: ' + path)
    return value, {'path': path, 'sha256': hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation-root', type=Path, default=DEFAULT_ROOT)
    root = parser.parse_args().evaluation_root.resolve()
    prior_script = root / 'hbq-cross-dataset-evidence-matrix-v1/build_public_index_v6.py'
    prior = json.loads(subprocess.run([sys.executable, str(prior_script), '--evaluation-root', str(root)],
                                      check=True, capture_output=True, text=True, encoding='utf-8').stdout)
    if prior.get('schema') != 'cwr_selected_public_evidence_index_v6':
        raise ValueError('Unexpected prior index')
    pilot, pilot_ref = source(root, 'hbq-sitw-reader-pilot-v1/aggregate.json',
                              'sitw_rated_public_aggregate_v1')
    sensitivity, sensitivity_ref = source(root, 'hbq-sitw-reader-pilot-v1/group-sensitivity.json',
                                          'sitw_leave_one_prompt_group_out_v1')
    if pilot['analysis_sha256'] != sensitivity['source_analysis_sha256']:
        raise ValueError('Pilot and sensitivity analysis bindings differ')
    output = {
        'schema': 'cwr_selected_public_evidence_index_v7',
        'base_index_v6': prior,
        'stories_in_the_wild_reader_pilot': {
            'planned_stories': pilot['planned_stories'],
            'completed_stories': pilot['completed_stories'],
            'available_cwr_scores': pilot['available_cwr_scores'],
            'direct_scored_stories': pilot['direct_scored_stories'],
            'candidate_projection': pilot['candidate_projection'],
            'axes': pilot['axes'],
            'leave_one_prompt_group_out': sensitivity['axes'],
            'sources': [pilot_ref, sensitivity_ref],
            'limitations': [
                'Selected, previously exposed development data; paired observations share stories and possibly readers.',
                'Pair credit is averaged equally over evaluable prompt groups; axes have different denominators and overall CWR is not a direct measurement of each reader dimension.',
                'The candidate reuses baseline verdicts; the post-hoc group sensitivity is not independent confirmation or a confidence interval.',
            ],
        },
        'scope': 'Selected published aggregates, with dependent and differing populations, scales and units; not a pooled leaderboard, independent confirmation or full project census.',
    }
    sys.stdout.buffer.write((json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
