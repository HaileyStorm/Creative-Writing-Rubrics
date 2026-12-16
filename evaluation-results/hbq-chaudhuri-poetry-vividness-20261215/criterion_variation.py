"""Describe saved poetry score variation without opening reader references."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

PRED = '2ac0e25e51f05994005514d7ded8e1caf28eccfa448f5a5d439813f9a1a47e47'
PREFIX = 'form.poetry.general_poetry.'
IDS = ('image_concrete', 'image_relation', 'diction', 'figurative', 'compression', 'no_cliche')

def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Changed source: ' + path.name)
    return json.loads(raw)

def score(q, ids):
    numerator = denominator = Fraction()
    for key in ids:
        row = q[PREFIX + key]
        state = row['verdict']
        if state in ('NOT_APPLICABLE', 'CANNOT_ASSESS'):
            continue
        if state not in ('YES', 'NO'):
            raise ValueError('Unexpected verdict')
        weight = Fraction(str(row['weight']))
        numerator += weight * (state == 'YES')
        denominator += weight
    return numerator / denominator if denominator else None

def sign(value):
    return (value > 0) - (value < 0)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--study-root', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    predictions = read(args.study_root / 'predictions-v2.private.json', PRED)
    if len(predictions['rows']) != 25:
        raise ValueError('Unexpected count')
    rows, weights = [], set()
    for row in predictions['rows']:
        n = row['ordinal']
        saved = read(args.study_root / f'live-chaudhuri-poetry-v2/case-{n:03d}/cwr/score.json', row['cwr']['score_sha256'])
        if len(saved['domains']) != 1:
            raise ValueError('Unexpected domains')
        q = {x['question_id']: x for x in saved['domains'][0]['questions']}
        if set(q) != {PREFIX + key for key in IDS}:
            raise ValueError('Criteria differ')
        weights.add(tuple((key, str(q[PREFIX + key]['weight'])) for key in IDS))
        base = score(q, IDS)
        if base is None or abs(float(base * 100) - row['cwr']['canonical']) > .000051:
            raise ValueError('Original score does not reproduce')
        without = score(q, IDS[:-1])
        if without is None:
            raise ValueError('No remaining assessed criteria')
        rows.append({'base': base, 'without': without, 'direct': Fraction(row['direct']),
                     'cliche': q[PREFIX + 'no_cliche']['verdict'],
                     'other_no': tuple(k for k in IDS[:-1] if q[PREFIX + k]['verdict'] == 'NO')})
    if len(weights) != 1 or Counter(r['cliche'] for r in rows) != {'YES': 18, 'NO': 7}:
        raise ValueError('Previously reported cohort differs')
    pairs = Counter()
    for a, b in combinations(rows, 2):
        before, after = sign(a['base'] - b['base']), sign(a['without'] - b['without'])
        pairs['all'] += 1
        pairs['base_tie' if before == 0 else 'base_strict'] += 1
        pairs['without_tie' if after == 0 else 'without_strict'] += 1
        if before and not after: pairs['strict_to_tie'] += 1
        if not before and after: pairs['tie_to_strict'] += 1
        if before and after and before != after: pairs['strict_reversal'] += 1
        if a['cliche'] != b['cliche']:
            pairs['different_cliche_verdict'] += 1
            if before: pairs['different_cliche_and_base_strict'] += 1
    groups = {}
    for verdict in ('YES', 'NO'):
        selected = [r for r in rows if r['cliche'] == verdict]
        groups[verdict] = {'cases': len(selected),
                           'canonical_score_counts': dict(sorted(Counter(str(r['base'] * 100) for r in selected).items())),
                           'without_cliche_score_counts': dict(sorted(Counter(str(r['without'] * 100) for r in selected).items())),
                           'direct_score_counts': dict(sorted(Counter(str(r['direct']) for r in selected).items())),
                           'cases_with_other_no': sum(bool(r['other_no']) for r in selected)}
    result = {'policy': 'poetry_saved_verdict_variation_v1', 'prediction_sha256': PRED,
              'cases': len(rows), 'fixed_weights': dict(next(iter(weights))), 'groups_by_no_cliche_verdict': groups,
              'model_only_pair_counts': dict(pairs), 'reader_reference_opened': False, 'provider_contact': False,
              'limitations': ['Removing a criterion is a post-hoc arithmetic projection over the same saved verdicts, not a new rubric judgment.',
                              'Direct vividness and no-cliche assess different constructs; their distributions do not establish correctness.',
                              'Selected poems and pairs are dependent, and this does not establish human alignment or causation.']}
    raw = (json.dumps(result, sort_keys=True, indent=2) + '\n').encode()
    with args.output.open('xb') as out:
        out.write(raw)
    print(json.dumps({'sha256': sha256(raw).hexdigest(), 'result': result}, sort_keys=True))

if __name__ == '__main__':
    main()
