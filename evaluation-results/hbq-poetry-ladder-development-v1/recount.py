"""Replay eleven saved poetry banks through the frozen ladder bridge, without ratings."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import runpy

import sys
if len(sys.argv) != 5:
    raise SystemExit('Usage: python recount.py <rating-tools> <study-root> <scorer-checkout> <bridge.py>')
ROOT, STUDY, REPO, BRIDGE = map(Path, sys.argv[1:])

def read(path, expected):
    raw = path.read_bytes()
    if len(raw) != expected['bytes'] or hashlib.sha256(raw).hexdigest() != expected['sha256']:
        raise ValueError('Input changed: ' + path.name)
    return raw

gate_raw = (ROOT / 'plan-01/prediction-completion.json').read_bytes()
if hashlib.sha256(gate_raw).hexdigest() != 'a0c5a7b2084a74d3672468abe48ace249bf8452facd26498c36204bc128f2c61':
    raise ValueError('Prediction inventory changed')
gate = json.loads(gate_raw)
study = STUDY
if len(gate['items']) != 11 or len({x['directory'] for x in gate['items']}) != 11:
    raise ValueError('Poetry cohort differs')
bridge_path = BRIDGE
if hashlib.sha256(bridge_path.read_bytes()).hexdigest() != '8cb793906914d6562ad5da2457d362e038a65a04c14ec4433355cbad4ff3c6e1':
    raise ValueError('Bridge changed')
os.environ['HBQRS_ROOT'] = str(REPO)
bridge = runpy.run_path(str(bridge_path))['Bridge'](REPO)
from hbqrs import weights
modules = bridge.core.load_modules(REPO / 'registry/all_modules.json')
bundle = bridge.core.resolve_bundle(bridge.core.load_bundles(REPO / 'bundles/all_bundles.json'), 'poetry.general')
modules, bundle, _ = weights.materialize_weight_profile(modules, bundle, None)
changes = Counter()
score_changes, total_questions = [], 0
for item in gate['items']:
    directory = item['directory']
    if Path(directory).name != directory:
        raise ValueError('Unexpected item directory')
    def record(name):
        key = directory + '/cwr/' + name
        return read(study / directory / 'cwr' / name, gate['files'][key])
    config = json.loads(record('run.json'))['configuration']
    saved = json.loads(record('score.json'))
    verdicts = [json.loads(line) for line in record('verdicts.jsonl').splitlines() if line.strip()]
    ids = config['question_ids']
    if config['bundle_id'] != 'poetry.general' or len(verdicts) != len(ids) or len(set(ids)) != len(ids):
        raise ValueError('Compiled bank differs')
    projection = bridge.score(modules, bundle, verdicts, artifact_id=config['artifact_id'], task_contract=None)
    base, candidate = projection['baseline_report'], projection['candidate_report']
    for field in ('status', 'final_score', 'coverage', 'hard_gate_status'):
        if base[field] != saved[field]:
            raise ValueError('Baseline replay differs: ' + field)
    if base['status'] != 'SCORED' or candidate['status'] != 'SCORED':
        raise ValueError('A score is not available')
    score_changes.append(round(candidate['final_score']['observed'] - base['final_score']['observed'], 6))
    total_questions += len(ids)
    changes.update(row['reason'] for row in projection['projection_changes'])

result = {'policy': 'poetry_ladder_current_runtime_v1', 'planned_poems': 12,
          'completed_poems_replayed': len(score_changes), 'question_positions': total_questions,
          'projection_changes_by_reason': dict(sorted(changes.items())),
          'poems_with_changed_observed_score': sum(x != 0 for x in score_changes),
          'observed_score_delta_range': [min(score_changes), max(score_changes)],
          'prediction_inventory_sha256': hashlib.sha256(gate_raw).hexdigest(),
          'human_ratings_read': False,
          'limitations': 'Selected exposed development poems, with one planned case excluded. Current-runtime replay, not historical candidate execution, provider attestation, human validation or candidate promotion.'}
raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
sys.stdout.buffer.write(raw)
