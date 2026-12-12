"""Replay every one-domain omission on an already-open development panel."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from fractions import Fraction
from itertools import combinations
import hashlib
import json
import os
from pathlib import Path
import runpy
import sys




def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Changed input: ' + path.name)
    return raw


def sign(value):
    return (value > 0) - (value < 0)


def credit(predicted, human):
    return Fraction(1, 2) if not predicted or not human else Fraction(int(predicted == human))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--visual-root', type=Path, required=True)
    parser.add_argument('--repo-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    VISUAL, REPO = args.visual_root, args.repo_root
    ROOT = VISUAL / 'psychdepth-practical-20261208'
    helper = ROOT / 'domain_reader_association_v1.py'
    read(helper, '9ec6574f66aff10106b89eb0b340c55f79478d430c0ead581decfddf9c58b05c')
    load = runpy.run_path(str(helper))['load']
    projection = load(ROOT / 'reference_projection.py', 'ad6178fb9893f33927219c4b25352dd0a72f105d1aced4aa5f364a429240ffec')
    scanner = load(VISUAL / 'psychdepth-cohort-v2-20261203/projector.py', 'e0937c90177f0325929fbb6523ff288272ba2739c6a2359460c99edacfb25318')
    ranks = load(ROOT / 'reader_association.py', '10882ba95c311f589056bcf480454db286efef11ed89f0373fd0a58d8184d211')
    qsha = '01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736'
    isha = '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'
    rsha = '7ff10ab2466e52ad9085d71cf30dde8db0b3335d6190eb517e2c45c044867c6c'
    psha = 'eb5bfb494f21b20c5b62dd0651ae95371ce8c8a893d0c37c8045ffb0d3019384'
    queue_raw = read(VISUAL / 'psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json', qsha)
    inventory = json.loads(read(ROOT / 'verified-predictions/manifest-known-through-061.json', isha))
    refs = projection.project(read(VISUAL / 'psychdepth-inputs-20261203/human_annotations.csv', rsha), queue_raw, scanner)
    readers = sorted({r['participant_id'] for r in refs})
    reference = {(r['study_id'], r['participant_id']): r for r in refs}
    queue = {r['ordinal']: r for r in json.loads(queue_raw)['entries']}
    entries = [r for r in inventory['records'] if r['case'] >= 5]
    if len(entries) != 51 or len(readers) != 5:
        raise ValueError('Panel differs')
    pins = json.loads(read(ROOT / 'repaired-quote-uncertainty-all-v1.json', psha))['source_pins']
    os.environ['HBQRS_ROOT'] = str(REPO)
    sys.path.insert(0, str(REPO / 'src'))
    from hbqrs import core, paths, weights
    read(REPO / 'src/hbqrs/core.py', pins['core_sha256'])
    read(REPO / 'src/hbqrs/weights.py', '56508e51ef2d245f941a92b085564999cf3eb7024d734784fb2e87dc799e4654')
    read(paths.registry_path(), pins['registry_sha256'])
    read(paths.bundles_path(), pins['bundle_file_sha256'])
    modules = core.load_modules(paths.registry_path())
    bundle = core.resolve_bundle(core.load_bundles(paths.bundles_path()), 'prose.short_story')
    modules, bundle, _ = weights.materialize_weight_profile(modules, bundle, None)
    expected = [('task', 8.0), ('character', 15.0), ('movement', 19.0), ('language', 16.0),
                ('setting', 9.0), ('effect', 10.0), ('fresh', 10.0), ('mechanics', 5.0), ('holistic', 8.0)]
    if [(d['domain_id'], d['points']) for d in bundle['domains']] != expected:
        raise ValueError('Baseline domain weights differ')
    alternatives = {}
    for domain, points in expected:
        alternative = deepcopy(bundle)
        for d in alternative['domains']:
            d['points'] = 0.0 if d['domain_id'] == domain else d['points'] * 100.0 / (100.0 - points)
        alternatives[domain] = alternative
    groups = defaultdict(list)
    statuses = {name: Counter() for name in alternatives}
    for entry in entries:
        n = entry['case']
        proof = json.loads(read(ROOT / f'verified-predictions/case-{n:03d}.json', entry['sha256']))['cwr_local_replay']
        base = ROOT / f'case-{n:03d}/cwr-run'
        raw = (base / 'verdicts.jsonl').read_bytes()
        verdicts = [json.loads(line) for line in raw.splitlines() if line.strip()]
        previous = None
        for number in range(1, 16):
            item = (base / f'responses/batch-{number:04d}.json').read_bytes()
            checkpoint = json.loads(item)
            if checkpoint['batch'] != number or checkpoint['previous_checkpoint_sha256'] != previous:
                raise ValueError('Checkpoint chain differs')
            previous = hashlib.sha256(item).hexdigest()
        if previous != proof['checkpoint_sha256'] or checkpoint['verdicts_sha256'] != hashlib.sha256(raw).hexdigest():
            raise ValueError('Verdict binding differs')
        saved = json.loads(read(base / 'score.json', proof['score_sha256']))
        original = core.score_bundle(modules, bundle, verdicts, artifact_id='story')
        if original['final_score'] != saved['final_score'] or original['coverage'] != saved['coverage']:
            raise ValueError('Baseline replay differs')
        if original['final_score']['observed'] is None:
            raise ValueError('Baseline unavailable')
        values = {'baseline': Fraction(str(original['final_score']['observed']))}
        for name, candidate in alternatives.items():
            outcome = core.score_bundle(modules, candidate, verdicts, artifact_id='story')
            statuses[name][original['status'] + '->' + outcome['status']] += 1
            if outcome['final_score']['observed'] is None:
                raise ValueError('Alternative unavailable')
            values[name] = Fraction(str(outcome['final_score']['observed']))
        sid = queue[n]['study_id']
        human = []
        for rid in readers:
            vals = [reference[sid, rid][k] for k in projection.QUALITY]
            if any(type(v) is not int for v in vals):
                raise ValueError('Reference incomplete')
            human.append(Fraction(sum(vals), len(vals)))
        groups[queue[n]['premise_id']].append({'scores': values, 'reader': human})
    summaries = {}
    for name in alternatives:
        counts = Counter()
        per_premise = []
        all_old, all_new, all_human = [], [], []
        for group in groups.values():
            before = after = Fraction()
            slots = 0
            for case in group:
                all_old.append(case['scores']['baseline'])
                all_new.append(case['scores'][name])
                all_human.append(sum(case['reader'], Fraction()) / len(readers))
            for a, b in combinations(group, 2):
                old, new = (sign(a['scores'][k] - b['scores'][k]) for k in ('baseline', name))
                counts['pairs'] += 1
                counts['strict_reversals'] += int(old * new == -1)
                counts['ties_created'] += int(old != 0 and new == 0)
                counts['ties_resolved'] += int(old == 0 and new != 0)
                for i in range(len(readers)):
                    h = sign(a['reader'][i] - b['reader'][i])
                    before += credit(old, h)
                    after += credit(new, h)
                    slots += 1
            if slots:
                per_premise.append((before / slots, after / slots))
            counts['reader_slots'] += slots
        if counts['pairs'] != 110 or counts['reader_slots'] != 550 or len(per_premise) != 10:
            raise ValueError('Pair scope differs')
        before = sum((x for x, _ in per_premise), Fraction()) / 10
        after = sum((y for _, y in per_premise), Fraction()) / 10
        summaries[name] = {'baseline_points': dict(expected)[name], 'pairs': dict(counts),
                           'status_transitions': dict(statuses[name]),
                           'equal_premise_credit': {'baseline': float(before), 'omitted': float(after),
                                                    'difference': float(after - before)},
                           'pooled_spearman_reader_mean': {'baseline': ranks._spearman(all_old, all_human),
                                                          'omitted': ranks._spearman(all_new, all_human)}}
    result = {'policy': 'psychdepth_all_domain_omissions_retrospective_v1',
              'cases': 51, 'premises': 10, 'domains': summaries,
              'source_pins': {'prediction_inventory_sha256': isha, 'queue_sha256': qsha,
                              'reference_sha256': rsha, 'baseline_scorer_bindings_sha256': psha},
              'limitations': ['Post-hoc development sensitivity with shared readers, stories and premises.',
                              'Proportionally redistributes a domain; leaves all saved judgments and penalties fixed.',
                              'Neither a causal estimate nor evidence for selecting a new profile or promoting a rubric.',
                              'Current-runtime saved-verdict replay does not authenticate historical provider execution.']}
    payload = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    target = args.output
    with target.open('xb') as f:
        f.write(payload)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({'sha256': hashlib.sha256(payload).hexdigest(), 'domains': summaries}, sort_keys=True))


if __name__ == '__main__':
    main()
