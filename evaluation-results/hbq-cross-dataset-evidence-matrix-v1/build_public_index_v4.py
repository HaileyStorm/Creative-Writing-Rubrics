"""Index published evidence with the Storyboard length-field correction."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

DEFAULT_ROOT = Path(__file__).resolve().parent.parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation-root', type=Path, default=DEFAULT_ROOT)
    root = parser.parse_args().evaluation_root.resolve()
    previous = root / 'hbq-cross-dataset-evidence-matrix-v1/build_public_index_v3.py'
    result = subprocess.run([sys.executable, str(previous), '--evaluation-root', str(root)],
                            check=True, capture_output=True, text=True, encoding='utf-8')
    base = json.loads(result.stdout)
    if base.get('schema') != 'cwr_selected_public_evidence_index_v3':
        raise ValueError('Unexpected base index')
    relative = 'hbq-storyboard-exposed-controls-v1/source-length-audit-v1.json'
    raw = (root / relative).read_bytes()
    correction = json.loads(raw)
    if correction.get('policy') != 'storyboard_exposed_source_wordcount_audit_v1':
        raise ValueError('Unexpected Storyboard correction')
    output = {'schema': 'cwr_selected_public_evidence_index_v4', 'base_index_v3': base,
              'storyboard_length_field_correction': correction,
              'correction_source': {'path': relative, 'sha256': hashlib.sha256(raw).hexdigest()},
              'interpretation': 'Earlier source_word_count keys name a source column; on all 47 examined rows that column equals decoded text character length, not verified whitespace word count.',
              'scope': 'Selected public aggregates only; no complete research census, original-provider authentication or candidate promotion.'}
    sys.stdout.buffer.write((json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + '\n').encode('utf-8'))

if __name__ == '__main__':
    main()
