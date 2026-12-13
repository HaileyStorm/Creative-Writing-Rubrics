"""Extend the selected index with a stopped Arabic-poetry study and sensitivity."""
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
    prior_script = root / 'hbq-cross-dataset-evidence-matrix-v1/build_public_index_v5.py'
    prior = json.loads(subprocess.run([sys.executable, str(prior_script), '--evaluation-root', str(root)],
                                      check=True, capture_output=True, text=True, encoding='utf-8').stdout)
    if prior.get('schema') != 'cwr_selected_public_evidence_index_v5':
        raise ValueError('Unexpected prior index')
    poetry, poetry_ref = source(root, 'hbq-arabic-poetry-stopped-prefix-v1/summary.json',
                                'arabic_poetry_stopped_prefix_aggregate_v1')
    readers, readers_ref = source(root, 'hbq-arabic-poetry-stopped-reader-agreement-v1/aggregate.json',
                                  'arabic_poetry_stopped_prefix_reader_agreement_v1')
    availability, availability_ref = source(root, 'hbq-narradetect-novel-pilot-v1/availability.json',
                                            'posthoc_direct_availability_v1')
    if (poetry['inputs']['plan_sha256'] != readers['inputs']['plan_sha256']
            or poetry['inputs']['held_sha256'] != readers['inputs']['held_sha256']
            or poetry['inputs']['analysis_sha256'] != readers['inputs']['prior_analysis_sha256']):
        raise ValueError('Study supplement bindings differ')
    # The v5 index retains the whole NarraDetect source hash but not its freeze.
    # Bind the supplement directly to that aggregate's declared freeze.
    narra, narra_ref = source(root, 'hbq-narradetect-novel-pilot-v1/aggregate.json',
                              'narradetect_novel_matched_pair_coder_v1')
    if availability['freeze_sha256'] != narra['freeze_sha256']:
        raise ValueError('NarraDetect freeze differs')
    output = {'schema': 'cwr_selected_public_evidence_index_v6', 'base_index_v5': prior,
              'arabic_poetry_stopped_prefix': {
                  'scope': poetry['scope'], 'matched_comparisons': poetry['matched_comparisons'],
                  'cwr_scalar': poetry['cwr_scalar'], 'comparator_scalar': poetry['comparator_scalar'],
                  'reader_agreement': readers['axes'], 'sources': [poetry_ref, readers_ref],
                  'limitations': poetry['limitations'] + readers['limitations']},
              'narradetect_availability_sensitivity': {
                  'dimensions': availability['dimensions'], 'sources': [availability_ref, narra_ref],
                  'limitations': availability['limitations']},
              'scope': 'Selected published aggregates, with dependent and differing populations, scales and units; not a pooled leaderboard, independent confirmation or full project census.'}
    sys.stdout.buffer.write((json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
