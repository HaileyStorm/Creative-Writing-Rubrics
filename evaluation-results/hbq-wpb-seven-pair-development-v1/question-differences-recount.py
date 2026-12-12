"""Aggregate which saved questions differ in applicability; no references read."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import argparse
parser = argparse.ArgumentParser(description='Recount report-visible applicability differences.')
parser.add_argument('private_directory', type=Path)
parser.add_argument('comparison_repository', type=Path)
args = parser.parse_args()
HERE = args.private_directory.resolve()
REPO = args.comparison_repository.resolve()
def sha(data):
    return hashlib.sha256(data).hexdigest()

runtime = REPO / 'src/hbqrs/decision_readiness.py'
if sha(runtime.read_bytes()) != '4eb93a0360817139ac9aaced1db011ebbd3f66dfbbd23bdec3741c3e5d343ee0':
    raise ValueError('Comparison runtime changed')
sys.path.insert(0, str(REPO / 'src'))
from hbqrs.decision_readiness import comparison_question_differences

inputs = (('predictions-freeze-v1.json', '352bf70a37d25b8b71d77c2dde25ca9e6114e2f813eafbf7baec8cbc5374e2c3'),)
rows = []
for name, expected in inputs:
    raw = (HERE / name).read_bytes()
    if sha(raw) != expected:
        raise ValueError('Prediction freeze changed')
    data = json.loads(raw)
    if data['reference_ratings_read'] is not False or data['human_targets_opened'] is not False:
        raise ValueError('Unexpected original freeze state')
    rows.extend(data['cases'])
if len(rows) != 7 or len({r['cell_id'] for r in rows}) != 7:
    raise ValueError('Unexpected pair inventory')
frequency, roles, sizes = Counter(), Counter(), []
for row in rows:
    reports = []
    for side in ('a', 'b'):
        raw = (HERE / 'live-pairs-v2' / row['cell_id'] / ('cwr-' + side) / 'score.json').read_bytes()
        if sha(raw) != row['score_and_verdict_hashes'][side]['score_sha256']:
            raise ValueError('Saved score changed')
        reports.append(json.loads(raw))
    changes = comparison_question_differences(*reports)['changes']
    sizes.append(len(changes))
    for change in changes:
        if change['different_fields'] != ['applicable']:
            raise ValueError('A non-applicability difference requires separate review')
        frequency[change['question_id']] += 1
        roles[change['role']] += 1
result = {'policy': 'wpb_seven_applicability_differences_v1', 'completed_pairs': len(rows),
          'differences_per_pair_sorted': sorted(sizes), 'distinct_criteria': len(frequency),
          'differences_by_scoring_role': dict(sorted(roles.items())),
          'criteria_by_pair_count': dict(sorted(frequency.items())),
          'prediction_freeze_sha256': [v for _, v in inputs], 'runtime_sha256': sha(runtime.read_bytes()),
          'limitations': ['Counts are pair incidences, not independent observations.',
                          'Applicability differences are not proof of incorrect judgments.',
                          'This is a selected, previously exposed development set; this diagnostic does not use preferences.']}
raw = (json.dumps(result, indent=2, sort_keys=True) + '\n').encode()
sys.stdout.buffer.write(raw)
