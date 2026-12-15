"""Explain frozen Next Chapter score differences using observed pair partitions."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path

PINS = {'predictions-v1.private.json': 'a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da',
        'references-released_scalar_coherence_v1.private.json': '779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67',
        'aggregate-released_scalar_coherence_v1.json': 'a510d0ea7f2b68cf9132e0383fbd7082f81334b8e5dc41faa9773e6d8d9bb07b'}
METHODS = ('canonical', 'confidence_projection', 'direct', 'shorter_word_count')
GROUPS = ('ceiling_tie', 'other_tie', 'canonical_correct', 'canonical_wrong')

def load(root, name):
    raw = (root / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError('source changed: ' + name)
    return json.loads(raw)

def sign(x):
    return (x > 0) - (x < 0)

def analyze(rows):
    contexts = defaultdict(list)
    for r in rows:
        contexts[r['context']].append(r)
    pooled = {g: {m: Counter() for m in METHODS} for g in GROUPS}
    contribution = {g: Fraction(0) for g in GROUPS}
    sums = {m: Fraction(0) for m in METHODS}
    used = human_ties = 0
    for group in contexts.values():
        n = 0
        credit = {m: Fraction(0) for m in METHODS}
        diff = {g: Fraction(0) for g in GROUPS}
        for a, b in combinations(group, 2):
            ref = sign(a['reference'] - b['reference'])
            if not ref:
                human_ties += 1
                continue
            n += 1
            direction = sign(a['canonical'] - b['canonical'])
            tag = ('ceiling_tie' if not direction and a['canonical'] == 100 else
                   'other_tie' if not direction else
                   'canonical_correct' if direction == ref else 'canonical_wrong')
            paircredit = {}
            for m in METHODS:
                d = sign(a[m] - b[m])
                outcome = 'tie' if not d else 'correct' if d == ref else 'wrong'
                pooled[tag][m][outcome] += 1
                paircredit[m] = Fraction(1, 2) if not d else Fraction(int(d == ref))
                credit[m] += paircredit[m]
            diff[tag] += paircredit['confidence_projection'] - paircredit['canonical']
        if n:
            used += 1
            for m in METHODS:
                sums[m] += credit[m] / n
            for g in GROUPS:
                contribution[g] += diff[g] / n
    if not used:
        raise ValueError('no evaluable context')
    result = {'common_cases': len(rows), 'evaluable_contexts': used, 'human_ties': human_ties,
              'equal_context_credit': {m: round(float(sums[m] / used), 8) for m in METHODS},
              'group_delta_contribution': {g: round(float(contribution[g] / used), 8) for g in GROUPS},
              'pooled_pair_groups': {}}
    for tag in GROUPS:
        counts = pooled[tag]
        denominators = {sum(d.values()) for d in counts.values()}
        if len(denominators) != 1:
            raise ValueError('method pair populations differ')
        result['pooled_pair_groups'][tag] = {'strict_pairs': denominators.pop(),
            'methods': {m: {k: counts[m][k] for k in ('correct', 'tie', 'wrong')} for m in METHODS}}
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--source', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    pred, refs, old = (load(a.source, name) for name in PINS)
    if refs['prediction_freeze_sha256'] != PINS['predictions-v1.private.json']:
        raise ValueError('reference is not bound to prediction freeze')
    panels = defaultdict(list)
    for n, (x, y) in enumerate(zip(pred['cases'], refs['cases'], strict=True), 1):
        if any(x[k] != y[k] for k in ('ordinal', 'population', 'context_ordinal', 'case_id', 'condition_sha256', 'story_sha256')) or x['ordinal'] != n:
            raise ValueError('identity mismatch')
        if y['state'] != 'accepted' or any(x[k] is None for k in ('canonical', 'confidence_projection', 'direct', 'words')):
            continue
        panels[x['population']].append({'context': x['context_ordinal'], 'reference': Fraction(y['target']),
            'canonical': Fraction(str(x['canonical'])), 'confidence_projection': Fraction(x['confidence_projection']),
            'direct': Fraction(str(x['direct'])), 'shorter_word_count': -x['words']})
    if set(panels) != {'crowdsource', 'inhouse'}:
        raise ValueError('unexpected populations')
    result = {name: analyze(rows) for name, rows in panels.items()}
    for name, value in result.items():
        expected = old['populations'][name]
        if value['common_cases'] != expected['common_cases'] or value['human_ties'] != expected['human_ties'] or value['evaluable_contexts'] != expected['evaluable_contexts']:
            raise ValueError('prior cohort differs')
        for method in METHODS:
            if abs(value['equal_context_credit'][method] - expected['methods'][method]['equal_context_mean_credit']) > 1e-7:
                raise ValueError('prior equal-context credit differs: ' + method)
    data = {'policy': 'nextchapter_coherence_pair_decomposition_v1', 'source_sha256': PINS,
            'analysis_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'populations': result,
            'limitations': 'Post-hoc decomposition of already exposed results. Pair groups depend on observed model and reader outcomes, share stories and contexts, and are not independent tests or causal explanations.'}
    a.output.mkdir(exist_ok=False)
    raw = (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with (a.output / 'aggregate.json').open('xb') as f:
        f.write(raw)
    print(json.dumps({'aggregate_sha256': hashlib.sha256(raw).hexdigest(), 'populations': result}))

if __name__ == '__main__':
    main()
