"""Exploratory 4-gram repetition control on already-opened chapter coherence data."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import re

PINS = {
    'prepared-private-v1/plan.json': 'bc1f1bca1c62b4910d528c529359c59e3aa84a1c3fde7620da6dfcfed0fc6978',
    'predictions-v1.private.json': 'a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da',
    'references-released_scalar_coherence_v1.private.json': '779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67',
    'aggregate-released_scalar_coherence_v1.json': 'a510d0ea7f2b68cf9132e0383fbd7082f81334b8e5dc41faa9773e6d8d9bb07b',
}

def load(root, name):
    data = (root / name).read_bytes()
    if sha256(data).hexdigest() != PINS[name]:
        raise ValueError('Changed study source: ' + name)
    return json.loads(data)

def f(value):
    return Fraction(str(value))

def repetition(text):
    tokens = re.findall(r"\w+(?:['\u2019]\w+)?", text.casefold(), flags=re.UNICODE)
    windows = list(zip(tokens, tokens[1:], tokens[2:], tokens[3:]))
    if not windows:
        raise ValueError('A selected story has fewer than four tokens')
    return Fraction(len(windows) - len(set(windows)), len(windows))

def sign(x):
    return (x > 0) - (x < 0)

def interval(values, seed):
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(float(sum((values[rng.randrange(n)] for _ in range(n)), Fraction()) / n) for _ in range(10000))
    return [draws[249], draws[9749]]

def analyze(root):
    plan = load(root, 'prepared-private-v1/plan.json')['cases']
    pred = load(root, 'predictions-v1.private.json')['cases']
    refs = load(root, 'references-released_scalar_coherence_v1.private.json')['cases']
    old = load(root, 'aggregate-released_scalar_coherence_v1.json')['populations']
    groups = defaultdict(list)
    for item, p, r in zip(plan, pred, refs, strict=True):
        identity = ('ordinal', 'case_id', 'population', 'context_ordinal', 'condition_sha256', 'story_sha256')
        if any(item[k] != p[k] or p[k] != r[k] for k in identity):
            raise ValueError('Selected identity changed')
        if p['canonical'] is None or p['confidence_projection'] is None or p['direct'] is None or r['state'] != 'accepted':
            continue
        path = root / 'inputs-private-v1' / item['story_path']
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != item['story_sha256']:
            raise ValueError('Selected story changed')
        groups[p['population'], p['context_ordinal']].append((p, r, repetition(raw.decode('utf-8'))))
    result = {}
    for population in ('crowdsource', 'inhouse'):
        counts = Counter(); context_scores = defaultdict(list); deltas = defaultdict(list)
        corrected_lower_cases, corrected_contexts = set(), set()
        for (pop, context), cases in groups.items():
            if pop != population:
                continue
            credits = defaultdict(list)
            for (p, r, rep), (q, s, other_rep) in combinations(cases, 2):
                human = sign(f(r['target']) - f(s['target']))
                if not human:
                    counts['reference_ties'] += 1
                    continue
                counts['strict_pairs'] += 1
                directions = {'canonical': sign(f(p['canonical']) - f(q['canonical'])) * human,
                              'confidence_projection': sign(f(p['confidence_projection']) - f(q['confidence_projection'])) * human,
                              'direct': sign(f(p['direct']) - f(q['direct'])) * human,
                              'lower_repetition': sign(other_rep - rep) * human}
                for name, direction in directions.items():
                    counts[name + ('_correct' if direction > 0 else '_wrong' if direction < 0 else '_ties')] += 1
                    credits[name].append((Fraction(0), Fraction(1, 2), Fraction(1))[direction + 1])
                if directions['canonical'] < 0 and directions['direct'] < 0:
                    counts['both_judges_wrong'] += 1
                    d = directions['lower_repetition']
                    counts['repetition_on_both_wrong_' + ('correct' if d > 0 else 'wrong' if d < 0 else 'ties')] += 1
                    if d > 0:
                        corrected_lower_cases.add(p['ordinal'] if human < 0 else q['ordinal'])
                        corrected_contexts.add(context)
            if credits:
                averages = {name: sum(v, Fraction()) / len(v) for name, v in credits.items()}
                for name, value in averages.items():
                    context_scores[name].append(value)
                for comparator in ('canonical', 'direct'):
                    deltas[comparator].append(averages['lower_repetition'] - averages[comparator])
        if counts['strict_pairs'] != old[population]['strict_pairs'] or counts['reference_ties'] != old[population]['human_ties']:
            raise ValueError('Reference denominator changed')
        for name in ('canonical', 'confidence_projection', 'direct'):
            actual = float(sum(context_scores[name], Fraction()) / len(context_scores[name]))
            if abs(actual - old[population]['methods'][name]['equal_context_mean_credit']) > 1e-8:
                raise ValueError('Existing method credit changed')
        scores = {name: float(sum(values, Fraction()) / len(values)) for name, values in context_scores.items()}
        result[population] = {'common_cases': sum(len(c) for (p, _), c in groups.items() if p == population),
                              'contexts': len(context_scores['lower_repetition']), 'pair_counts': dict(counts),
                              'both_wrong_corrected_distinct_lower_reference_stories': len(corrected_lower_cases),
                              'both_wrong_corrected_distinct_contexts': len(corrected_contexts),
                              'equal_context_credit': scores,
                              'lower_repetition_minus': {k: {'difference': float(sum(v, Fraction()) / len(v)),
                                  'paired_context_bootstrap_95_percent': interval(v, 20261214)} for k, v in deltas.items()}}
    return {'policy': 'nextchapter_posthoc_repeated_4gram_control_v1', 'source_sha256': PINS,
            'method': 'Casefold, extract Unicode word tokens with optional internal apostrophe; repeated-window fraction is (four-token windows minus distinct four-token windows) / all four-token windows. Rank lower repetition higher.',
            'limitation': 'Post-hoc hypothesis chosen after inspecting examples; context bootstrap is descriptive, and repetition may be intentional. Not independent confirmation or a rubric change.',
            'populations': result}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study-root', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    data = (json.dumps(analyze(args.study_root), sort_keys=True, indent=2) + '\n').encode()
    if args.output:
        with args.output.open('xb') as fp:
            fp.write(data)
    print(data.decode(), end='')
    print('sha256:', sha256(data).hexdigest())

if __name__ == '__main__':
    main()
