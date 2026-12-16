"""Compare fixed predictions with held-out individual ratings on existing cases."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
import io
from itertools import combinations, product
import json
from pathlib import Path
import random
import statistics

PINS = {
    'selection.private.json': 'bc1e58b1e9aaecb257473937213f31249d5dbd72d978abf50ccec0fa5d6f69d1',
    'predictions.private.json': '82a2e17c5064590ce0490c08b09c827bf205d8eb6f4bb763b7fbd0c5cc21b032',
    'aggregate.json': '24bf66fde1e98524e2b1564185ed7649378d867994123166265d7c554f5e3804',
    'reference': '0d8742afe2d30503900fcd3801ee41a485e54ac6916818cfde50e8a1ddccb3b7',
}

def read(path, key):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[key]:
        raise ValueError('Unexpected input bytes: ' + key)
    return raw

def sign(a, b):
    return (a > b) - (a < b)

def add(counter, predicted, observed):
    counter['tie' if predicted == 0 else 'agree' if predicted == observed else 'oppose'] += 1

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--study-dir', type=Path, required=True)
    ap.add_argument('--reference', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    selected = json.loads(read(a.study_dir / 'selection.private.json', 'selection.private.json'))['cases']
    prediction = json.loads(read(a.study_dir / 'predictions.private.json', 'predictions.private.json'))['rows']
    aggregate = json.loads(read(a.study_dir / 'aggregate.json', 'aggregate.json'))
    cases = {row['source_id']: row for row in selected}
    preds = {row['source_id']: row for row in prediction}
    if len(cases) != 32 or len(preds) != 32 or cases.keys() != preds.keys():
        raise ValueError('Case membership differs')
    for ident, row in preds.items():
        if row['story_sha256'] != cases[ident]['story_sha256'] or row['words'] != cases[ident]['words']:
            raise ValueError('Prediction binding differs')
    ratings = {ident: [] for ident in cases}
    source = read(a.reference, 'reference')
    for row in csv.DictReader(io.StringIO(source.decode('utf-8-sig'), newline='')):
        ident = row['story_id']
        if ident not in cases:
            continue
        text = '\n'.join(row[f'sent{i}'] for i in range(1, 6))
        if row['type'] != 'Human' or sha256(text.encode()).hexdigest() != cases[ident]['story_sha256']:
            raise ValueError('Reference story differs')
        if row['clearness'].strip() not in {'1', '2', '3', '4', '5'}:
            raise ValueError('Unexpected missing or invalid rating')
        ratings[ident].append(int(row['clearness']))
    if sum(map(len, ratings.values())) != 199 or any(len(v) < 2 for v in ratings.values()):
        raise ValueError('Rating count differs')
    names = ('direct', 'seven', 'longer', 'direct_then_seven', 'direct_then_longer', 'other_ratings_mean')
    slots = {name: Counter() for name in names}
    mean_pairs = {name: Counter() for name in names[:-1]}
    within = Counter()
    strict_slots = tied_slots = 0
    for values in ratings.values():
        for x, y in combinations(values, 2):
            within['same' if x == y else 'different'] += 1
    for left, right in combinations(cases, 2):
        x, y = preds[left], preds[right]
        direct = sign(x['direct'], y['direct'])
        seven = sign(Fraction(x['seven']), Fraction(y['seven']))
        longer = sign(x['words'], y['words'])
        guesses = {'direct': direct, 'seven': seven, 'longer': longer,
                   'direct_then_seven': direct or seven, 'direct_then_longer': direct or longer}
        lx, ry = ratings[left], ratings[right]
        mean_sign = sign(Fraction(sum(lx), len(lx)), Fraction(sum(ry), len(ry)))
        if mean_sign:
            for name, guess in guesses.items():
                add(mean_pairs[name], guess, mean_sign)
        for lval, rval in product(lx, ry):
            observed = sign(lval, rval)
            if not observed:
                tied_slots += 1
                continue
            strict_slots += 1
            peer = sign(Fraction(sum(lx) - lval, len(lx) - 1), Fraction(sum(ry) - rval, len(ry) - 1))
            for name, guess in {**guesses, 'other_ratings_mean': peer}.items():
                add(slots[name], guess, observed)
    for name, cnt in mean_pairs.items():
        prior = aggregate['methods'][name]
        if (cnt['agree'], cnt['tie'], cnt['oppose']) != (prior['match'], prior['tie'], prior['opposition']):
            raise ValueError('Previous aggregate does not reproduce: ' + name)
    # Split ratings within each story, without assuming IDs for individual readers.
    # Repeated splits describe this panel; they are not independent experiments.
    rng = random.Random(20261216)
    split_credits, split_strict_counts = [], []
    for _ in range(1000):
        halves = {}
        for ident, values in ratings.items():
            shuffled = values[:]
            rng.shuffle(shuffled)
            cut = len(shuffled) // 2
            halves[ident] = (Fraction(sum(shuffled[:cut]), cut),
                             Fraction(sum(shuffled[cut:]), len(shuffled) - cut))
        compared = Counter()
        for left, right in combinations(cases, 2):
            first = sign(halves[left][0], halves[right][0])
            if first:
                add(compared, sign(halves[left][1], halves[right][1]), first)
        n = sum(compared.values())
        if not n:
            raise ValueError('No strict first-half pairs')
        split_strict_counts.append(n)
        split_credits.append(float(Fraction(2 * compared['agree'] + compared['tie'], 2 * n)))
    sorted_credits = sorted(split_credits)
    out_methods = {}
    for name, cnt in slots.items():
        if sum(cnt.values()) != strict_slots:
            raise ValueError('Incomplete slot partition')
        out_methods[name] = {'agree': cnt['agree'], 'tie': cnt['tie'], 'oppose': cnt['oppose'],
                             'credit': str(Fraction(2 * cnt['agree'] + cnt['tie'], 2 * strict_slots))}
    result = {'policy': 'natural_clarity_rating_pair_reliability_v1', 'inputs_sha256': PINS,
              'cases': len(cases), 'ratings': sum(map(len, ratings.values())),
              'within_story_rating_pairs': dict(within), 'strict_rating_pair_slots': strict_slots,
              'tied_rating_pair_slots': tied_slots, 'methods': out_methods,
              'random_split': {'seed': 20261216, 'splits': 1000,
                  'first_group_size': 'floor(n/2) within each story',
                  'strict_first_half_pairs_min': min(split_strict_counts),
                  'strict_first_half_pairs_max': max(split_strict_counts),
                  'second_half_credit_median': statistics.median(split_credits),
                  'second_half_credit_p025': sorted_credits[24],
                  'second_half_credit_p975': sorted_credits[974]},
              'limitations': ['Post-hoc on the same stories and previously opened references.',
                  'Rating-pair slots reuse stories and potentially readers; rater identities unavailable.',
                  'Peer means exclude each selected rating, not all ratings by that person on other stories.',
                  'Peer means use multiple ratings and are not a single-reader comparison or human ceiling.',
                  'Individual-rating ordering is not an elicited pairwise vote.',
                  'Random-split percentiles describe dependent partitions of this fixed panel, not a confidence interval.']}
    raw = (json.dumps(result, sort_keys=True, indent=2) + '\n').encode()
    with a.output.open('xb') as f:
        f.write(raw)
    print(json.dumps({'sha256': sha256(raw).hexdigest(), 'strict_slots': strict_slots,
                      'tied_slots': tied_slots, 'methods': out_methods, 'random_split': result['random_split']}, sort_keys=True))

if __name__ == '__main__':
    main()
