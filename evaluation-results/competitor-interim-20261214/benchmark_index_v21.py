"""Add the completed standalone outline comparison to the selected index."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SOURCE_SHA256 = '9812ed26209d07ae7ad97337ca7a8602eceee4bc9cc48233f7dda1af4f6d0bd2'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evaluation-root', type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    previous = json.loads(subprocess.run(
        [sys.executable, str(root / 'competitor-interim-20261214/benchmark_index_v20.py'),
         '--evaluation-root', str(root)], check=True, capture_output=True).stdout)
    if previous['schema'] != 'cwr_selected_competitor_index_v20':
        raise ValueError('Previous index differs')
    raw = (root / 'hbq-doc-outline-holdout-20261215/continuation-analysis-v1.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError('Outline aggregate changed')
    source = json.loads(raw)
    if (source['policy'], source['planned_pairs'], source['completed_pairs'],
            source['metadata']['eligible_pairs'], source['screen']) != (
            'doc_outline_holdout_continuation_analysis_v1', 24, 23, 11, 'insufficient'):
        raise ValueError('Study identity or coverage differs')
    if source['metadata']['q1_strict'] + source['metadata']['q1_tie'] + source['metadata']['q1_missing'] != 23:
        raise ValueError('Reader partition differs')
    for name in ('feature', 'direct', 'length'):
        item = source['common'][name]
        if item['n'] != 5 or sum(item[k] for k in ('agree', 'opposite', 'tie')) != 5:
            raise ValueError('Common pair partition differs')
        if abs(item['credit'] - (item['agree'] + item['tie'] / 2) / 5) > 1e-12:
            raise ValueError('Common pair credit differs')
    result = {'schema': 'cwr_selected_competitor_index_v21', 'base_index_v20': previous,
              'standalone_outline_continuation': {'source_sha256': SOURCE_SHA256, **source}}
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())


if __name__ == '__main__':
    main()
