"""Aggregate post-hoc sensitivity for saved sole-evidence quote repairs."""
from collections import Counter
from copy import deepcopy
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(os.environ['CWR_PRIVATE_STUDY']).resolve()
REPO = Path(os.environ['CWR_REPO']).resolve()
MANIFEST_SHA = '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'


def read(path, expected=None):
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if expected is not None and digest != expected:
        raise ValueError('Source changed: ' + path.name)
    return raw, digest


def main():
    manifest_raw, _ = read(HERE / 'verified-predictions/manifest-known-through-061.json', MANIFEST_SHA)
    records = [r for r in json.loads(manifest_raw)['records'] if r['case'] >= 5]
    if len(records) != 51 or len({r['case'] for r in records}) != 51:
        raise ValueError('Prediction inventory differs')
    os.environ['HBQRS_ROOT'] = str(REPO)
    sys.path.insert(0, str(REPO / 'src'))
    from hbqrs import core, paths, weights
    modules = core.load_modules(paths.registry_path())
    bundle = core.resolve_bundle(core.load_bundles(paths.bundles_path()), 'prose.short_story')
    modules, bundle, _ = weights.materialize_weight_profile(modules, bundle, None)
    verdict_states, directions, changes, statuses = Counter(), Counter(), [], Counter()
    affected_cases = 0
    for entry in records:
        n = entry['case']
        pred_raw, _ = read(HERE / f'verified-predictions/case-{n:03d}.json', entry['sha256'])
        proof = json.loads(pred_raw)['cwr_local_replay']
        root = HERE / f'case-{n:03d}/cwr-run'
        verdict_raw, verdict_sha = read(root / 'verdicts.jsonl')
        verdicts = [json.loads(line) for line in verdict_raw.splitlines() if line.strip()]
        if len(verdicts) != 178 or len({v['question_id'] for v in verdicts}) != 178:
            raise ValueError('Verdict inventory differs')
        by_id = {v['question_id']: v for v in verdicts}
        previous = None
        sole = set()
        for batch in range(1, 16):
            raw, digest = read(root / f'responses/batch-{batch:04d}.json')
            checkpoint = json.loads(raw)
            if checkpoint['batch'] != batch or checkpoint['previous_checkpoint_sha256'] != previous:
                raise ValueError('Checkpoint chain differs')
            previous = digest
            for event in checkpoint.get('normalization_audit', []):
                if (event['from'], event['to'], event['reason']) != ('exact_quote', 'summary', 'not_verbatim'):
                    raise ValueError('Unexpected repair')
                verdict = by_id[event['question_id']]
                if len(verdict['evidence']) == 1:
                    sole.add(event['question_id'])
        if previous != proof['checkpoint_sha256'] or checkpoint['verdicts_sha256'] != verdict_sha:
            raise ValueError('Final checkpoint or verdict file differs')
        if not sole:
            continue
        affected_cases += 1
        saved_raw, _ = read(root / 'score.json', proof['score_sha256'])
        saved = json.loads(saved_raw)
        baseline = core.score_bundle(modules, bundle, verdicts, artifact_id='story')
        if baseline['final_score'] != saved['final_score'] or baseline['coverage'] != saved['coverage']:
            raise ValueError(f'Scorer does not reproduce saved case {n}')
        hypothetical = deepcopy(verdicts)
        for verdict in hypothetical:
            if verdict['question_id'] in sole:
                if verdict['verdict'] not in ('YES', 'NO'):
                    raise ValueError('Unexpected repaired verdict')
                verdict_states[verdict['verdict']] += 1
                verdict['verdict'] = 'CANNOT_ASSESS'
        alternative = core.score_bundle(modules, bundle, hypothetical, artifact_id='story')
        old, new = baseline['final_score']['observed'], alternative['final_score']['observed']
        if old is None or new is None:
            directions['unavailable'] += 1
        else:
            delta = Decimal(str(new)) - Decimal(str(old))
            changes.append(delta)
            directions['increase' if delta > 0 else 'decrease' if delta < 0 else 'unchanged'] += 1
        old_bounds, new_bounds = baseline['final_score'], alternative['final_score']
        for key in ('lower', 'upper'):
            delta = Decimal(str(new_bounds[key])) - Decimal(str(old_bounds[key]))
            directions[key + ('_increase' if delta > 0 else '_decrease' if delta < 0 else '_unchanged')] += 1
        coverage_delta = Decimal(str(alternative['coverage'])) - Decimal(str(baseline['coverage']))
        directions['coverage_' + ('increase' if coverage_delta > 0 else 'decrease' if coverage_delta < 0 else 'unchanged')] += 1
        statuses[baseline['status'] + '->' + alternative['status']] += 1
    if affected_cases != 12 or verdict_states != Counter({'NO': 11, 'YES': 1}):
        raise ValueError('Previously established repair inventory differs')
    result = {'policy': 'repaired_quote_uncertainty_sensitivity_51_v1', 'planned_cases': 51,
              'affected_cases': affected_cases, 'changed_verdicts': dict(verdict_states),
              'directions': dict(directions), 'status_transitions': dict(statuses),
              'observed_delta': {'minimum': float(min(changes)) if changes else None,
                                 'maximum': float(max(changes)) if changes else None,
                                 'mean': float(sum(changes) / len(changes)) if changes else None},
              'source_pins': {'manifest_sha256': MANIFEST_SHA,
                              'core_sha256': read(REPO / 'src/hbqrs/core.py')[1],
                              'registry_sha256': read(paths.registry_path())[1],
                              'bundle_file_sha256': read(paths.bundles_path())[1]},
              'limitations': 'Post-hoc hypothetical recoding of all sole-evidence repaired quotes; non-verbatim wording does not prove a verdict wrong or unsupported. Selected stories and criteria are dependent. This is not a prospective policy evaluation, new judgment, population estimate or human validation. Saved verdicts and scores remain unchanged.'}
    payload = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    target = Path.cwd() / 'repaired-quote-uncertainty-all-v1.json'
    with target.open('xb') as f:
        f.write(payload)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({'sha256': hashlib.sha256(payload).hexdigest(), 'cases': affected_cases,
                      'verdicts': dict(verdict_states), 'directions': dict(directions), 'observed_delta': result['observed_delta']}))


if __name__ == '__main__':
    main()
