"""Independently recount paired loop-aware development outcomes and score endpoints."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'nextchapter-coherence-20261214'
PINS = {
    ROOT / 'predictions-private-v1.json': 'e40731c8e07b03c03aa7379a8331f55fec0ef50dd63c903e571536abe202aee5',
    ROOT / 'aggregate-v1.json': 'cb017af099fbeaf19ea4e6258d89be806ca0b214e9261b949bcdc49b77738997',
    SOURCE / 'predictions-v1.private.json': 'a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da',
    SOURCE / 'references-released_scalar_coherence_v1.private.json': '779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67',
}

def load(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[path]: raise ValueError('Changed input: ' + path.name)
    return json.loads(raw)

def compare(groups, names):
    contexts = defaultdict(list); totals = Counter(); joint = Counter()
    for group in groups.values():
        v = defaultdict(list)
        for a, b in combinations(group, 2):
            human = Fraction(a['reference']) - Fraction(b['reference'])
            if not human:
                totals['reference_ties'] += 1
                continue
            totals['strict_pairs'] += 1; labels = {}
            for name in names:
                d = human * (Fraction(str(a[name])) - Fraction(str(b[name])))
                label = 'correct' if d > 0 else 'wrong' if d < 0 else 'tie'
                totals[f'{name}_{label}'] += 1; labels[name] = label
                v[name].append(Fraction(1) if d > 0 else Fraction(0) if d < 0 else Fraction(1, 2))
            if 'new' in labels and 'baseline' in labels:
                joint[labels['baseline'] + '_' + labels['new']] += 1
        if v:
            for name in names: contexts[name].append(sum(v[name], Fraction()) / len(v[name]))
    return {'counts': dict(totals), 'joint_baseline_new': dict(joint),
            'evaluable_contexts': len(contexts[names[0]]),
            'equal_context_credit': {k: float(sum(v, Fraction()) / len(v)) for k, v in contexts.items()}}

def main():
    new = load(ROOT / 'predictions-private-v1.json')['rows']
    expected = load(ROOT / 'aggregate-v1.json')['populations']
    baseline = load(SOURCE / 'predictions-v1.private.json')['cases']
    refs = load(SOURCE / 'references-released_scalar_coherence_v1.private.json')['cases']
    populations = {}
    for pop in ('crowdsource', 'inhouse'):
        groups = defaultdict(list); canonical_groups = defaultdict(list); extremes = {k: Counter() for k in ('new', 'baseline', 'reference')}
        for row in new:
            if row['population'] != pop: continue
            p, r = baseline[row['original_ordinal'] - 1], refs[row['original_ordinal'] - 1]
            if any(row[k] != p[k] or row[k] != r[k] for k in ('case_id', 'population', 'context_ordinal', 'story_sha256', 'condition_sha256')):
                raise ValueError('Case join differs')
            if row['coherence'] is None or p['direct'] is None or r['state'] != 'accepted': continue
            record = {'new': row['coherence'], 'baseline': p['direct'], 'reference': r['target'], 'canonical': p['canonical']}
            groups[row['context_ordinal']].append(record)
            if p['canonical'] is not None: canonical_groups[row['context_ordinal']].append(record)
            for name in extremes:
                value = Fraction(record[name]); extremes[name]['n'] += 1
                extremes[name]['floor'] += int(value == 1)
                extremes[name]['ceiling'] += int(value == 5)
                extremes[name]['near_floor'] += int(value <= Fraction(7, 5))
                extremes[name]['near_ceiling'] += int(value >= Fraction(23, 5))
        main_comparison = compare(groups, ('new', 'baseline'))
        for name in ('new', 'baseline'):
            if abs(main_comparison['equal_context_credit'][name] - expected[pop]['equal_context_credit'][name]) > 1e-10:
                raise ValueError('Existing paired mean differs')
            for label in ('correct', 'wrong', 'tie'):
                expected_count = expected[pop]['counts'].get(name + ('_ties' if label == 'tie' else '_' + label), 0)
                if main_comparison['counts'].get(name + '_' + label, 0) != expected_count:
                    raise ValueError('Existing pair partition differs')
        populations[pop] = {'common_cases': sum(map(len, groups.values())), 'direct_comparison': main_comparison,
            'matched_1_to_5_endpoints': {k: dict(v) for k, v in extremes.items()},
            'canonical_common_cases': sum(map(len, canonical_groups.values())),
            'canonical_subset_comparison': compare(canonical_groups, ('new', 'baseline', 'canonical'))}
    result = {'policy': 'loop_judge_development_recount_v1', 'source_sha256': {p.name: v for p, v in PINS.items()},
              'endpoint_definition': 'exact endpoints and within 10% of the 1–5 range; matched cases only', 'populations': populations}
    raw = (json.dumps(result, indent=2, sort_keys=True) + '\n').encode()
    with (ROOT / 'recount-v1.json').open('xb') as f: f.write(raw)
    print(raw.decode(), end=''); print('sha256:', sha256(raw).hexdigest())

if __name__ == '__main__': main()
