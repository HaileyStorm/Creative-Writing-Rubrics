"""Index selected published alignment and repeatability aggregates.

This is not the complete program census. All inputs are public report files;
overlapping cohorts and dependent pairs must not be added as independent work.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
SOURCES = {
    'hanna_matched': 'hbq-hanna-matched10-development-v1/aggregate.json',
    'historical_repeats': 'hbq-historical-leaf-repeatability-v1/result.json',
    'p2_repeats': 'hbq-p2-repeatability-pooled-20261115/aggregate.json',
    'ttcw_repeats': 'hbq-sol-ttcw-selected-repeats-20261026/aggregates.json',
    'batch_comparison': 'hbq-batch-stable-disagreement-v1/result.json',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation-root', type=Path, default=DEFAULT_ROOT)
    root = parser.parse_args().evaluation_root.resolve()
    previous = root / 'hbq-cross-dataset-evidence-matrix-v1/build_public_index_v2.py'
    completed = subprocess.run(
        [sys.executable, str(previous), '--evaluation-root', str(root)],
        check=True, capture_output=True, text=True, encoding='utf-8',
    )
    base = json.loads(completed.stdout)
    if base['schema'] != 'cwr_selected_public_evidence_index_v2':
        raise ValueError('Unexpected base index')
    docs, sources = {}, {}
    for name, relative in SOURCES.items():
        raw = (root / relative).read_bytes()
        docs[name] = json.loads(raw)
        sources[name] = {'path': relative, 'sha256': hashlib.sha256(raw).hexdigest()}
    historical = docs['historical_repeats']
    p2 = docs['p2_repeats']
    ttcw = docs['ttcw_repeats']
    batch = docs['batch_comparison']
    result = {
        'schema': 'cwr_selected_public_evidence_index_v3',
        'scope': 'Selected published summaries; not the complete program census or a release decision.',
        'base_index_v2': base,
        'additional_sources': sources,
        'hanna_matched_development': docs['hanna_matched'],
        'repeatability': {
            'historical': {
                'requested_provider': historical['historical_requested_provider'],
                'cohorts': [
                    {'cohort': row['cohort'], 'items': row['items'], 'metrics': row['metrics']}
                    for row in historical['rows']
                ],
                'interpretation': historical['interpretation'],
            },
            'p2': p2,
            'ttcw': {
                'raw_leaf_agreement': ttcw['HBQ_raw_leaf_agreement'],
                'evidence_set_overlap': ttcw['evidence_set_overlap'],
                'order_comparison': ttcw['HBQ_order_comparison'],
                'limitations': ttcw['limitations'],
            },
            'batch': {key: batch[key] for key in (
                'study', 'questions', 'runs_per_arm', 'same_repetition_agreement',
                'all_cross_run_agreement', 'stable_in_both_arms_same_state',
                'stable_in_both_arms_different_state', 'different_modal_state')},
        },
        'limitations': [
            'Different cohorts, rubric versions, designs and units are not a common leaderboard.',
            'Repeated items and leaves are dependent; these summaries do not establish human correctness.',
            'The selected index omits published and private evidence and is not a request or leaf census.',
            'Source hashes and projection do not establish original provider or backend identity.',
            'No candidate promotion or prospective improvement follows.',
        ],
    }
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
