"""Add the matched Chaudhuri poetry comparison to the selected index."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SOURCE_SHA256 = '537627421e6aa26486fed04521e1154b35037612bcabd89f807bf2ea0a4ef6ed'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evaluation-root', type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    previous = json.loads(subprocess.run([sys.executable, str(root / 'competitor-interim-20261214/benchmark_index_v21.py'), '--evaluation-root', str(root)], check=True, capture_output=True).stdout)
    if previous['schema'] != 'cwr_selected_competitor_index_v21':
        raise ValueError('Prior index differs')
    raw = (root / 'hbq-chaudhuri-poetry-vividness-20261215/analysis-v1.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError('Poetry aggregate differs')
    source = json.loads(raw)
    if (source['planned_poems'], source['matched_poems'], source['screen']) != (25, 25, 'passed'):
        raise ValueError('Study geometry differs')
    for row in source['methods_common_pairs'].values():
        if row['strict_pairs'] != 299 or row['reference_ties'] != 1 or sum(row[k] for k in ('agree', 'opposite', 'ties')) != 299:
            raise ValueError('Pair partition differs')
        if abs(row['credit'] - (row['agree'] + row['ties'] / 2) / 299) > 1e-12:
            raise ValueError('Pair credit differs')
    result = {'schema': 'cwr_selected_competitor_index_v22', 'base_index_v21': previous,
              'chaudhuri_poetry_vividness': {'source_sha256': SOURCE_SHA256, **source}}
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())

if __name__ == '__main__':
    main()
