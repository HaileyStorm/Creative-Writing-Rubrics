"""Describe saved seven-criterion judgments; outputs aggregate counts only."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--study-dir', type=Path, required=True, help='private study live-v1 directory')
parser.add_argument('--freeze', type=Path, required=True, help='private frozen predictions JSON')
args = parser.parse_args()
ROOT = args.study_dir
FREEZE = args.freeze

def sha(data):
    return hashlib.sha256(data).hexdigest()

frozen = json.loads(FREEZE.read_bytes())
assert frozen['completed_cases'] == frozen['planned_cases'] == 32
assert frozen['replayed_native_receipts'] == 64
assert sha(FREEZE.read_bytes()) == '82a2e17c5064590ce0490c08b09c827bf205d8eb6f4bb763b7fbd0c5cc21b032'
counts = {}
for item in frozen['rows']:
    case = ROOT / f"case-{item['ordinal']:03d}"
    completed = (case / 'completed.json').read_bytes()
    assert sha(completed) == item['completion_sha256']
    meta = json.loads(completed)
    verdict_bytes = (case / 'cwr' / 'verdicts.jsonl').read_bytes()
    assert sha(verdict_bytes) == meta['cwr']['verdicts_sha256']
    rows = [json.loads(line) for line in verdict_bytes.splitlines() if line]
    assert len(rows) == 7 and len({row['question_id'] for row in rows}) == 7
    for row in rows:
        qid, state, conf = row['question_id'], row['verdict'], row['confidence']
        assert state in ('YES', 'NO', 'NOT_APPLICABLE', 'CANNOT_ASSESS')
        assert isinstance(conf, (int, float)) and not isinstance(conf, bool) and 0 <= conf <= 1
        c = counts.setdefault(qid, {'states': Counter(), 'confidence': Counter()})
        c['states'][state] += 1
        if state in ('YES', 'NO'):
            c['confidence'][str(conf)] += 1
assert len(counts) == 7 and all(sum(c['states'].values()) == 32 for c in counts.values())
out = {'cases': 32, 'observations': 224, 'freeze_sha256': sha(FREEZE.read_bytes()),
       'criteria': {k: {'states': dict(sorted(v['states'].items())), 'assessed_confidence_counts': dict(sorted(v['confidence'].items(), key=lambda x: float(x[0])))} for k, v in sorted(counts.items())},
       'limits': 'Descriptive same-model same-panel judgments, not criterion redundancy, calibration, causal explanation, or generalization.'}
print(json.dumps(out, indent=2, sort_keys=True))
