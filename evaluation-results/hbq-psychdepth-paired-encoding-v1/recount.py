"""Recount admitted verdict transitions from the six private saved arms.

Usage: python recount.py <psychdepth-practical-directory>
The inputs include private evidence; only aggregate counts are emitted.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

PINS = {
    (8, 'recorded'): 'ff1b2f24f74a780b6987b08e1f91f8d2cc562f2a4dd49e135202b72bdce79c4d',
    (8, 'cp1252_alternative'): '128f00396eb5112a540c378c68cfd61f84e9671f7b5128c6e6f062a2804aded8',
    (10, 'recorded'): 'd51d70918314872a6d968810df00512dae412dab289ab3ab3a4cba5dfda40bf5',
    (10, 'cp1252_alternative'): '19b82cba8b9216e7a858652b1a0db9c546af9d7a54424bc22f35642549eeb0d9',
    (12, 'recorded'): '6300fdbb451520bdbbba6fd325e55614c5ccb1bbc5699ef1390a34ce9e153ed5',
    (12, 'cp1252_alternative'): '0d2bc48085c89ad5b4b669f90984461f1e413b3fe19c6611f9ab3a9bbcbfde1f',
}
PLAN_SHA = 'f16ec2ba0dda0aac47561e76a7b4f8b1ac1f197e42fb063313ce52e9a9c93729'

def read(path, sha):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError('Input bytes changed: ' + path.name)
    return json.loads(data)

def main(root):
    plan = read(root / 'encoding-probe-frozen-v1/plan.json', PLAN_SHA)
    ids = plan['criterion_ids']
    if len(ids) != 12 or len(set(ids)) != 12:
        raise ValueError('Criterion inventory differs')
    counts = {qid: Counter() for qid in ids}
    for case in (8, 10, 12):
        arms = {}
        for label in ('recorded', 'cp1252_alternative'):
            path = root / 'encoding-probe-live-v1' / f'case-{case:03d}' / label / 'accepted.json'
            value = read(path, PINS[(case, label)])
            if value['case'] != case or value['label'] != label:
                raise ValueError('Arm identity differs')
            rows = value['verdicts']
            mapping = {row['question_id']: row['verdict'] for row in rows}
            if len(rows) != 12 or set(mapping) != set(ids) or any(x not in {'YES', 'NO', 'CANNOT_ASSESS', 'NOT_APPLICABLE'} for x in mapping.values()):
                raise ValueError('Verdict inventory differs')
            arms[label] = mapping
        for qid in ids:
            counts[qid][arms['recorded'][qid] + '_to_' + arms['cp1252_alternative'][qid]] += 1
    output = {'cases': 3, 'criterion_count': len(ids),
              'transitions': {qid: dict(sorted(counts[qid].items())) for qid in sorted(ids)}}
    print(json.dumps(output, sort_keys=True, indent=2))

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
