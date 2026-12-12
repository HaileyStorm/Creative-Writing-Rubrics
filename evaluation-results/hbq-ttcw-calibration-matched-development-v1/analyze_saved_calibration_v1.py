"""Compare the two saved TTCW prompt conditions on their four matched inputs."""
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def read(path):
    return path.read_bytes()

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

logical_raw = read(ROOT / 'package-v1/manifest.json')
if digest(logical_raw) != '81e68d83d031877def9b64583857f9284dad954fc0ad88ce5986e9b20916eb7e':
    raise ValueError('Logical manifest changed')
recovery_raw = read(ROOT / 'calibration-saved-result-recovery-20261212.json')
if digest(recovery_raw) != 'b315564fc44f89333a896dcc6510d73625ca82cef10c718a2929bce8bdf97df1':
    raise ValueError('Saved result recovery changed')
if json.loads(recovery_raw)['requests_verified'] != 8:
    raise ValueError('Incomplete verified request inventory')
groups = defaultdict(dict)
states = {'YES', 'NO', 'CANNOT_ASSESS', 'NOT_APPLICABLE'}
for row in json.loads(logical_raw)['requests']:
    run = ROOT / 'live-v1' / row['id']
    finished = json.loads(read(run / 'completed.json'))
    provider_raw = read(run / 'provider.json')
    admission_raw = read(run / 'admission.json')
    if digest(provider_raw) != finished['provider']['sha256'] or digest(admission_raw) != finished['admission']['sha256']:
        raise ValueError('Saved record changed')
    if json.loads(admission_raw).get('accepted') is not True:
        raise ValueError('Unaccepted response')
    provider = json.loads(provider_raw)
    raw = read(run / provider['provider_artifacts']['codex_message']['path'])
    if digest(raw) != finished['final']['sha256']:
        raise ValueError('Saved response changed')
    verdicts = json.loads(raw)['verdicts']
    result = {v['test_id']: v['verdict'] for v in verdicts}
    expected = {f'ttcw-{i:02d}' for i in range(1, 15)}
    if len(verdicts) != 14 or set(result) != expected or not set(result.values()) <= states:
        raise ValueError('Unexpected verdict inventory')
    if row['arm'] in groups[row['story_id']]:
        raise ValueError('Duplicate arm')
    groups[row['story_id']][row['arm']] = result
if len(groups) != 4 or any(set(arms) != {'original', 'calibrated'} for arms in groups.values()):
    raise ValueError('Incomplete matched stories')
by_criterion = {f'ttcw-{i:02d}': Counter() for i in range(1, 15)}
for arms in groups.values():
    for criterion, counts in by_criterion.items():
        counts[arms['original'][criterion] + '_to_' + arms['calibrated'][criterion]] += 1
summary = {
    'policy': 'matched_ttcw_calibration_saved_verdicts_v1',
    'logical_manifest_sha256': digest(logical_raw),
    'saved_result_recovery_sha256': digest(recovery_raw),
    'planned_stories': 4, 'available_stories': len(groups),
    'planned_matched_criterion_positions': 56,
    'transitions': {k: dict(sorted(v.items())) for k, v in sorted(by_criterion.items())},
    'limitations': 'Four selected synthetic development stories, one observation per arm and nonrandom alternating order. Neither arm is human ground truth. This does not establish repeatability, accuracy, human alignment or candidate promotion. Original process exit remains unavailable.',
}
raw = (json.dumps(summary, sort_keys=True, indent=2) + '\n').encode('utf-8')
with (ROOT / 'calibration-matched-summary-v1.json').open('xb') as file:
    file.write(raw)
    file.flush()
    os.fsync(file.fileno())
print(json.dumps({'summary_sha256': digest(raw), 'available_stories': len(groups), 'transitions': summary['transitions']}, sort_keys=True))
