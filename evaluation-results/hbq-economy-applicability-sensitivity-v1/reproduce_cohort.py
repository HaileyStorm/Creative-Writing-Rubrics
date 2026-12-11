"""Describe saved applicability states and hypothetical score sensitivity.

No reference ratings or source prose are read. Counterfactuals are scorer inputs,
not new judgments; the original evidence and explanation remain unchanged.
"""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(sys.argv[1])
REPO = Path(sys.argv[2])
QUESTION = 'core.economy_and_relevance.no_flattening'

def read(path, pin=None):
    data = path.read_bytes()
    if pin is not None and sha256(data).hexdigest() != pin:
        raise ValueError('Input changed: ' + path.name)
    return data

inventory_pin = '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'
inventory = json.loads(read(HERE / 'verified-predictions/manifest-known-through-061.json', inventory_pin))
entries = [r for r in inventory['records'] if r['case'] >= 5]
if len(entries) != 51 or len({r['case'] for r in entries}) != 51:
    raise ValueError('Unexpected cohort')
os.environ['HBQRS_ROOT'] = str(REPO)
sys.path.insert(0, str(REPO / 'src'))
from hbqrs import core, paths, weights

source_pins = {
    'scorer_sha256': '47b7c589f83969d3112bf9db0ba842eac5a63fe5efa8a19249ab44afc8901b3e',
    'registry_sha256': 'ea3a62183cae49b9d56f2254ed852d8139de369e38101a17f7fc31e8e0bba206',
    'bundle_sha256': 'f723c79e7061cd4fbc8715010d4453760fd14f08c56ecb712756d5624b39ae75',
    'inventory_sha256': inventory_pin,
}
read(REPO / 'src/hbqrs/core.py', source_pins['scorer_sha256'])
read(paths.registry_path(), source_pins['registry_sha256'])
read(paths.bundles_path(), source_pins['bundle_sha256'])
modules = core.load_modules(paths.registry_path())
bundle = core.resolve_bundle(core.load_bundles(paths.bundles_path()), 'prose.short_story')
modules, bundle, _ = weights.materialize_weight_profile(modules, bundle, None)
states = Counter()
shifts = {'YES': [], 'CANNOT_ASSESS': []}
coverage_changes = []
status_changes = Counter()
for entry in entries:
    n = entry['case']
    proof = json.loads(read(HERE / f'verified-predictions/case-{n:03d}.json', entry['sha256']))['cwr_local_replay']
    root = HERE / f'case-{n:03d}/cwr-run'
    raw = read(root / 'verdicts.jsonl')
    verdicts = [json.loads(line) for line in raw.splitlines() if line.strip()]
    previous = None
    for batch in range(1, proof['batch_count'] + 1):
        checkpoint_raw = read(root / f'responses/batch-{batch:04d}.json')
        checkpoint = json.loads(checkpoint_raw)
        if checkpoint['batch'] != batch or checkpoint['previous_checkpoint_sha256'] != previous:
            raise ValueError('Checkpoint chain changed')
        previous = sha256(checkpoint_raw).hexdigest()
    if previous != proof['checkpoint_sha256'] or checkpoint['verdicts_sha256'] != sha256(raw).hexdigest():
        raise ValueError('Verdicts not bound to checkpoint')
    saved = json.loads(read(root / 'score.json', proof['score_sha256']))
    base = core.score_bundle(modules, bundle, verdicts, artifact_id='story')
    if any(base[k] != saved[k] for k in ('status', 'final_score', 'coverage')):
        raise ValueError('Baseline score differs')
    matches = [v for v in verdicts if v['question_id'] == QUESTION]
    if len(matches) != 1:
        raise ValueError('Unexpected criterion count')
    state = matches[0]['verdict']
    states[state] += 1
    if state != 'NOT_APPLICABLE':
        continue
    for alternative in shifts:
        changed = deepcopy(verdicts)
        next(v for v in changed if v['question_id'] == QUESTION)['verdict'] = alternative
        score = core.score_bundle(modules, bundle, changed, artifact_id='story')
        if score['final_score']['observed'] is None or base['final_score']['observed'] is None:
            raise ValueError('Unexpected unscored case')
        shifts[alternative].append(round(score['final_score']['observed'] - base['final_score']['observed'], 4))
        status_changes[base['status'] + '->' + score['status']] += 1
        if alternative == 'CANNOT_ASSESS':
            coverage_changes.append(round(score['coverage'] - base['coverage'], 4))

def summarize(values):
    if not values:
        return {'count': 0, 'mean': None, 'min': None, 'max': None}
    return {'count': len(values), 'mean': round(sum(values) / len(values), 6),
            'min': min(values), 'max': max(values)}

result = {
    'policy': 'saved_flattening_cohort_sensitivity_v1', 'cases': len(entries),
    'saved_state_counts': dict(sorted(states.items())),
    'hypothetical_score_shifts_for_saved_not_applicable': {k: summarize(v) for k, v in shifts.items()},
    'cannot_assess_coverage_shift': summarize(coverage_changes),
    'status_transitions_across_both_alternatives': dict(sorted(status_changes.items())),
    'source_pins': source_pins,
    'limitations': 'Post-hoc selected complete development subset. Direct scorer probes retain original evidence and explanations; they are not admitted verdicts or proof that any saved state was wrong. No human references, new judgments, or provider calls. Reproduced saved numeric fields do not attest the historical binary or establish generalization.',
}
out = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
sys.stdout.buffer.write(out)
