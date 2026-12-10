"""Post-hoc score-order sensitivity after sole-evidence repairs become unknown."""
from collections import Counter
from copy import deepcopy
from decimal import Decimal
from itertools import combinations
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(os.environ['CWR_PRIVATE_STUDY']).resolve()
VISUAL = HERE.parent
REPO = Path(os.environ['CWR_REPO']).resolve()


def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Bound input differs: ' + path.name)
    return raw


def sign(value):
    return (value > 0) - (value < 0)


def compare(rows):
    counts = Counter()
    for a, b in combinations(rows, 2):
        counts['planned_pairs'] += 1
        if None in (a['old'], a['new'], b['old'], b['new']):
            counts['unavailable'] += 1
            continue
        counts['evaluable'] += 1
        counts['involving_changed_case'] += int(a['changed'] or b['changed'])
        old = sign(a['old'] - b['old'])
        new = sign(a['new'] - b['new'])
        if old == new:
            counts['same_order_or_tie'] += 1
        elif old == 0:
            counts['tie_resolved'] += 1
        elif new == 0:
            counts['tie_created'] += 1
        else:
            counts['strict_reversal'] += 1
            from hbqrs.decision_readiness import interval_comparison
            relation = interval_comparison(a['report'], b['report'])
            counts['reversal_comparison_' + relation['relation'] + '_' + relation['reason']] += 1
            ai, bi = a['report']['final_score'], b['report']['final_score']
            if None in (ai['lower'], ai['upper'], bi['lower'], bi['upper']):
                counts['reversal_bounds_unavailable'] += 1
            elif ai['lower'] > bi['upper'] or bi['lower'] > ai['upper']:
                counts['reversal_original_bounds_separated'] += 1
            else:
                counts['reversal_original_bounds_overlap_or_touch'] += 1
    return dict(counts)


def main():
    manifest_sha = '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'
    queue_sha = '01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736'
    aggregate_sha = 'eb5bfb494f21b20c5b62dd0651ae95371ce8c8a893d0c37c8045ffb0d3019384'
    records = [r for r in json.loads(read(HERE / 'verified-predictions/manifest-known-through-061.json', manifest_sha))['records'] if r['case'] >= 5]
    queue = {r['ordinal']: r for r in json.loads(read(VISUAL / 'psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json', queue_sha))['entries']}
    previous_result = json.loads(read(HERE / 'repaired-quote-uncertainty-all-v1.json', aggregate_sha))
    if len(records) != 51 or len({r['case'] for r in records}) != 51:
        raise ValueError('Saved inventory differs')
    os.environ['HBQRS_ROOT'] = str(REPO)
    sys.path.insert(0, str(REPO / 'src'))
    from hbqrs import core, paths, weights
    pins = previous_result['source_pins']
    read(REPO / 'src/hbqrs/core.py', pins['core_sha256'])
    read(paths.registry_path(), pins['registry_sha256'])
    read(paths.bundles_path(), pins['bundle_file_sha256'])
    modules = core.load_modules(paths.registry_path())
    bundle = core.resolve_bundle(core.load_bundles(paths.bundles_path()), 'prose.short_story')
    modules, bundle, _ = weights.materialize_weight_profile(modules, bundle, None)
    rows, changed_states = [], Counter()
    for entry in records:
        n = entry['case']
        proof = json.loads(read(HERE / f'verified-predictions/case-{n:03d}.json', entry['sha256']))['cwr_local_replay']
        root = HERE / f'case-{n:03d}/cwr-run'
        verdict_raw = (root / 'verdicts.jsonl').read_bytes()
        verdicts = [json.loads(line) for line in verdict_raw.splitlines() if line.strip()]
        if len(verdicts) != 178 or len({v['question_id'] for v in verdicts}) != 178:
            raise ValueError('Verdict inventory differs')
        by_id = {v['question_id']: v for v in verdicts}
        previous = None
        sole = set()
        for number in range(1, 16):
            raw = (root / f'responses/batch-{number:04d}.json').read_bytes()
            checkpoint = json.loads(raw)
            if checkpoint['batch'] != number or checkpoint['previous_checkpoint_sha256'] != previous:
                raise ValueError('Checkpoint chain differs')
            previous = hashlib.sha256(raw).hexdigest()
            for event in checkpoint.get('normalization_audit', []):
                if (event['from'], event['to'], event['reason']) != ('exact_quote', 'summary', 'not_verbatim'):
                    raise ValueError('Unexpected repair')
                if len(by_id[event['question_id']]['evidence']) == 1:
                    sole.add(event['question_id'])
        if previous != proof['checkpoint_sha256'] or checkpoint['verdicts_sha256'] != hashlib.sha256(verdict_raw).hexdigest():
            raise ValueError('Final checkpoint differs')
        saved = json.loads(read(root / 'score.json', proof['score_sha256']))
        old = saved['final_score']['observed']
        new = old
        if sole:
            baseline = core.score_bundle(modules, bundle, verdicts, artifact_id='story')
            if baseline['final_score'] != saved['final_score'] or baseline['coverage'] != saved['coverage']:
                raise ValueError('Baseline did not reproduce')
            amended = deepcopy(verdicts)
            for verdict in amended:
                if verdict['question_id'] in sole:
                    changed_states[verdict['verdict']] += 1
                    verdict['verdict'] = 'CANNOT_ASSESS'
            alternative = core.score_bundle(modules, bundle, amended, artifact_id='story')
            new = alternative['final_score']['observed']
        rows.append({'premise': queue[n]['premise_id'], 'changed': bool(sole), 'report': saved,
                     'old': None if old is None else Decimal(str(old)),
                     'new': None if new is None else Decimal(str(new))})
    if sum(r['changed'] for r in rows) != previous_result['affected_cases'] or changed_states != Counter({'NO': 11, 'YES': 1}):
        raise ValueError('Repair sensitivity inventory differs')
    all_pairs = compare(rows)
    same_premise = Counter()
    for premise in {r['premise'] for r in rows}:
        same_premise.update(compare([r for r in rows if r['premise'] == premise]))
    result = {'policy': 'repaired_quote_pair_order_sensitivity_v3', 'cases': len(rows),
              'all_pairs': all_pairs, 'same_premise_pairs': dict(same_premise),
              'source_pins': {'prediction_manifest_sha256': manifest_sha, 'queue_sha256': queue_sha,
                              'prior_sensitivity_sha256': aggregate_sha,
                              'comparison_source_sha256': hashlib.sha256((REPO / 'src/hbqrs/decision_readiness.py').read_bytes()).hexdigest()},
              'limitations': 'Post-hoc hypothetical recoding does not prove any original judgment wrong or unsupported. Pairwise orders use rounded saved point scores; selected stories and pairs are dependent. This is not a prospective experiment, a human-alignment analysis, or evidence of a population effect. Saved results remain unchanged.'}
    payload = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    target = Path.cwd() / 'repaired-quote-pair-order-v3.json'
    with target.open('xb') as f:
        f.write(payload)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({'sha256': hashlib.sha256(payload).hexdigest(), 'all_pairs': all_pairs,
                      'same_premise_pairs': dict(same_premise)}))


if __name__ == '__main__':
    main()
