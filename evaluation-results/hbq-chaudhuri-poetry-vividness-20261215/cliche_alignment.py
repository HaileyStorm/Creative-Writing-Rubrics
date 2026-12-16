"""Compare original and no-cliche score projections on exposed poem ratings."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

PRED = '2ac0e25e51f05994005514d7ded8e1caf28eccfa448f5a5d439813f9a1a47e47'
REF = '820644d012289f40cf6179aa2771c97a81e42aa37e5aafbe57f51afa9a68e208'
PREFIX = 'form.poetry.general_poetry.'
IDS = ('image_concrete', 'image_relation', 'diction', 'figurative', 'compression', 'no_cliche')

def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Changed input: ' + path.name)
    return json.loads(raw)

def project(q, ids):
    n = d = Fraction()
    for name in ids:
        value = q[PREFIX + name]
        if value['verdict'] in ('NOT_APPLICABLE', 'CANNOT_ASSESS'):
            continue
        if value['verdict'] not in ('YES', 'NO'):
            raise ValueError('Unknown verdict')
        weight = Fraction(str(value['weight']))
        n += weight * (value['verdict'] == 'YES')
        d += weight
    return n / d if d else None

def sign(v):
    return (v > 0) - (v < 0)

def summarize(rows, selector=lambda a, b: True):
    counts = {key: Counter() for key in ('canonical', 'masked', 'direct')}
    human_ties = 0
    for a, b in combinations(rows, 2):
        if not selector(a, b):
            continue
        human = sign(a['human'] - b['human'])
        if not human:
            human_ties += 1
            continue
        for method, c in counts.items():
            model = sign(a[method] - b[method])
            c['tie' if model == 0 else 'agree' if model == human else 'oppose'] += 1
    result = {}
    for method, c in counts.items():
        total = c['agree'] + c['oppose'] + c['tie']
        value = Fraction(2*c['agree'] + c['tie'], 2*total) if total else None
        result[method] = {'agree': c['agree'], 'oppose': c['oppose'], 'ties': c['tie'],
                          'strict_reader_pairs': total, 'credit_exact': str(value) if value is not None else None,
                          'credit': float(value) if value is not None else None}
    return {'reader_ties': human_ties, 'methods': result}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--study-root', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    p = read(args.study_root/'predictions-v2.private.json', PRED)
    ref = read(args.study_root/'reference-v1.private.json', REF)
    refs = {x['ordinal']: x for x in ref['rows']}
    if len(p['rows']) != 25 or set(refs) != set(range(1, 26)) or ref['prediction_sha256'] != PRED:
        raise ValueError('Cohort or reference differs')
    rows = []
    for entry in p['rows']:
        i = entry['ordinal']
        saved = read(args.study_root/f'live-chaudhuri-poetry-v2/case-{i:03d}/cwr/score.json', entry['cwr']['score_sha256'])
        if len(saved['domains']) != 1:
            raise ValueError('Unexpected domains')
        q = {x['question_id']: x for x in saved['domains'][0]['questions']}
        if set(q) != {PREFIX + k for k in IDS}:
            raise ValueError('Criteria differ')
        base, masked = project(q, IDS), project(q, IDS[:-1])
        if base is None or masked is None or abs(float(100*base) - entry['cwr']['canonical']) > .000051:
            raise ValueError('Score mismatch')
        rows.append({'human': Fraction(refs[i]['vividness_mean']), 'canonical': base,
                     'masked': masked, 'direct': Fraction(entry['direct']),
                     'cliche': q[PREFIX + 'no_cliche']['verdict']})
    overall = summarize(rows)
    old = read(args.study_root/'analysis-v1.json', '537627421e6aa26486fed04521e1154b35037612bcabd89f807bf2ea0a4ef6ed')
    for method in ('canonical', 'direct'):
        for field in ('agree', 'opposite', 'ties', 'strict_pairs'):
            current = overall['methods'][method][{'opposite':'oppose', 'strict_pairs':'strict_reader_pairs'}.get(field, field)]
            if current != old['methods_common_pairs'][method][field]:
                raise ValueError('Prior comparison does not reproduce')
    delta = Fraction(overall['methods']['masked']['credit_exact']) - Fraction(overall['methods']['canonical']['credit_exact'])
    rng = Random(20261216)
    draws = []
    for _ in range(2000):
        sample = [rows[rng.randrange(len(rows))] for _ in rows]
        stats = summarize(sample)['methods']
        if stats['canonical']['credit_exact'] is not None:
            draws.append(Fraction(stats['masked']['credit_exact']) - Fraction(stats['canonical']['credit_exact']))
    draws.sort()
    interval = [float(draws[int((len(draws)-1)*.025)]), float(draws[int((len(draws)-1)*.975)])] if draws else None
    result = {'policy':'poetry_cliche_mask_alignment_v1', 'prediction_sha256':PRED, 'reference_sha256':REF,
              'cases':len(rows), 'overall':overall,
              'different_cliche_verdict':summarize(rows, lambda a,b:a['cliche']!=b['cliche']),
              'same_cliche_verdict':summarize(rows, lambda a,b:a['cliche']==b['cliche']),
              'masked_minus_canonical_exact':str(delta), 'masked_minus_canonical':float(delta),
              'poem_bootstrap_95':interval, 'bootstrap_draws':len(draws), 'seed':20261216,
              'provider_contact':False,
              'limitations':['Post-hoc arithmetic on the same previously exposed 25-poem panel, not a new judge or independent test.',
                             'The poem bootstrap conditions on the selected poems and their observed reader means; shared readers and reference uncertainty are not resampled.',
                             'No-cliche and reader vividness are different constructs; this does not establish criterion correctness or justify changing the rubric.']}
    raw = (json.dumps(result, sort_keys=True, indent=2) + '\n').encode()
    with args.output.open('xb') as out:
        out.write(raw)
    print(json.dumps({'sha256':sha256(raw).hexdigest(), 'result':result}, sort_keys=True))

if __name__ == '__main__':
    main()
