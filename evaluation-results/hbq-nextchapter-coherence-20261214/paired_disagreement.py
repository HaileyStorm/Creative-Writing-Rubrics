"""Compare paired coherence rankings using already-opened, frozen local evidence."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

PINS = {
    'predictions-v1.private.json': 'a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da',
    'references-released_scalar_coherence_v1.private.json': '779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67',
    'aggregate-released_scalar_coherence_v1.json': 'a510d0ea7f2b68cf9132e0383fbd7082f81334b8e5dc41faa9773e6d8d9bb07b',
}

def fraction(value):
    return Fraction(str(value))

def load(root, name):
    raw = (root / name).read_bytes()
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError('Frozen input changed: ' + name)
    return json.loads(raw)

def orientation(x, y):
    difference = x - y
    return (difference > 0) - (difference < 0)

def analyze(root):
    predictions = load(root, 'predictions-v1.private.json')['cases']
    references = load(root, 'references-released_scalar_coherence_v1.private.json')['cases']
    prior = load(root, 'aggregate-released_scalar_coherence_v1.json')['populations']
    groups = defaultdict(list)
    for p, r in zip(predictions, references, strict=True):
        identity = ('ordinal', 'case_id', 'population', 'context_ordinal', 'condition_sha256', 'story_sha256')
        if any(p[k] != r[k] for k in identity):
            raise ValueError('Prediction/reference identity mismatch')
        if any(p[k] is None for k in ('canonical', 'confidence_projection', 'direct')) or r['state'] != 'accepted':
            continue
        groups[p['population'], p['context_ordinal']].append((p, r))
    result = {}
    for population in ('crowdsource', 'inhouse'):
        matrix = Counter()
        counts = Counter()
        extremes = {k: Counter() for k in ('canonical', 'confidence_projection', 'direct')}
        context_wins = Counter()
        context_credits = defaultdict(list)
        for (pop, _), cases in groups.items():
            if pop != population:
                continue
            for p, _ in cases:
                for name, lo, hi in (('canonical', 0, 100), ('confidence_projection', 0, 1), ('direct', 1, 5)):
                    val = fraction(p[name]); span = Fraction(hi - lo)
                    extremes[name]['n'] += 1
                    extremes[name]['exact_floor'] += int(val == lo)
                    extremes[name]['exact_ceiling'] += int(val == hi)
                    extremes[name]['near_floor'] += int(val <= lo + span / 10)
                    extremes[name]['near_ceiling'] += int(val >= hi - span / 10)
            credits = defaultdict(list)
            for (p, r), (q, s) in combinations(cases, 2):
                human = orientation(fraction(r['target']), fraction(s['target']))
                if not human:
                    counts['reference_ties'] += 1
                    continue
                counts['strict_pairs'] += 1
                decisions = {}
                for name in ('canonical', 'confidence_projection', 'direct'):
                    d = orientation(fraction(p[name]), fraction(q[name])) * human
                    decisions[name] = ('wrong', 'tie', 'correct')[d + 1]
                    credits[name].append((Fraction(0), Fraction(1, 2), Fraction(1))[d + 1])
                matrix[(decisions['canonical'], decisions['direct'])] += 1
                counts['canonical_direct_opposite_strict'] += int({decisions['canonical'], decisions['direct']} == {'correct', 'wrong'})
            if credits:
                averages = {name: sum(v, Fraction()) / len(v) for name, v in credits.items()}
                for name, avg in averages.items():
                    context_credits[name].append(avg)
                diff = averages['direct'] - averages['canonical']
                context_wins['direct_higher' if diff > 0 else 'canonical_higher' if diff < 0 else 'equal'] += 1
        baseline = prior[population]
        if counts['strict_pairs'] != baseline['strict_pairs'] or counts['reference_ties'] != baseline['human_ties']:
            raise ValueError('Pair denominator differs from published analysis')
        for name, values in context_credits.items():
            observed = sum(values, Fraction()) / len(values)
            if abs(float(observed) - baseline['methods'][name]['equal_context_mean_credit']) > 1e-8:
                raise ValueError('Prior method credit differs')
        result[population] = {
            'common_cases': sum(v['n'] for k, v in extremes.items() if k == 'canonical'),
            'strict_pairs': counts['strict_pairs'], 'reference_ties': counts['reference_ties'],
            'canonical_direct_opposite_strict': counts['canonical_direct_opposite_strict'],
            'canonical_by_direct': {f'{a}_{b}': matrix[a, b] for a in ('correct', 'tie', 'wrong') for b in ('correct', 'tie', 'wrong')},
            'context_credit_comparison': dict(context_wins),
            'matched_case_extremes': {k: dict(v) for k, v in extremes.items()},
        }
    return {'policy': 'nextchapter_posthoc_paired_disagreement_v1',
            'source_sha256': PINS, 'near_endpoint_definition': 'at or within 10% of each declared score range',
            'limitation': 'Post-hoc within-context pairs share cases; released reference scalar aggregation is unspecified.',
            'populations': result}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study-root', required=True, type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    raw = (json.dumps(analyze(args.study_root), indent=2, sort_keys=True) + '\n').encode()
    if args.output:
        with args.output.open('xb') as f:
            f.write(raw)
    print(raw.decode(), end='')
    print('sha256:', sha256(raw).hexdigest())

if __name__ == '__main__':
    main()
