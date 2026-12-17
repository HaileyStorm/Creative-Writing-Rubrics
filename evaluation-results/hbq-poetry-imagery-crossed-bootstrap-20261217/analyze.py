"""Post-hoc joint reader/poem resampling of the existing imagery comparison.

Reads only previously opened observations; emits aggregate results, never
individual ratings or texts. This does not rerun either model.
"""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'poetry-sensory-reader-20261216'
VIS = Path.home() / '.codex/visualizations/2026/11/03/01a1a2a6-4320-7242-9fdc-0646e9ff6e1a'
PREP = VIS / 'poetry-sensory-reader-20261216/prepared-v1'
PLAN = '1853f3634f7e4296622dcc8f4829b61310389c5880c290fd4f5ee88ff8350270'
PRED = '939f59370272f692ab37552877f92d1576d2d6e86cd432c7b62c2bb93d690d69'
REF = 'ff552f4492165b0245a2725c1d2c8b904761b93a68fbd44e6e7ac3ede626df45'
PROJECTOR = '80a903c46ebd3235f74ad129700a953eb461571ece65d44936ff96624c9a5b8c'
FREEZER = 'd9f86d58dba4661b462da85e3eafe9c62bbfd863475f61685654cd577c8b0a8f'
PREVIOUS = '771d006e48d0cdc3d8f4f11038f197ef0007434b58ba6de76bf9f7563a908f18'
N_DRAWS = 4000
SEED = 20261217


def checked(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError('Input differs: ' + path.name)
    return raw


def load(path, digest):
    return json.loads(checked(path, digest))


def sign(a, b):
    return (a > b) - (a < b)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private-source', type=Path, default=SOURCE)
    parser.add_argument('--output', type=Path, default=HERE / 'aggregate-v1.json')
    args = parser.parse_args()
    source_root = args.private_source.resolve(strict=True)
    sys.path.insert(0, str(source_root))
    checked(source_root / 'freeze.py', FREEZER)
    projector = checked(source_root / 'project_references.py', PROJECTOR).decode('utf-8')
    needle = 'return rows, diagnostics, {panel: len(panel_used[panel]) for panel in PANEL_IDS}'
    if projector.count(needle) != 1:
        raise ValueError('Existing reader projector seam differs')
    ns = {'__name__': 'crossed_reader_projection', '__file__': str(source_root / 'project_references.py')}
    exec(compile(projector.replace(needle, needle + ', dispositions'), ns['__file__'], 'exec'), ns)
    plan = load(PREP / 'plan.json', PLAN)
    pred = load(source_root / 'predictions-v1.private.json', PRED)
    reference = load(source_root / 'reader-means-v1.private.json', REF)
    previous = load(source_root / 'individual-reader-aggregate-v1.json', PREVIOUS)
    if (pred['plan_sha256'] != PLAN or pred['replayed_native_receipts'] != 81
            or reference['predictions_sha256'] != PRED or len(plan['cases']) != 27):
        raise ValueError('Frozen prediction binding differs')
    prior = VIS / 'poetry-imagery-reserve-20261214/project_references_combined_v1.py'
    checked(prior, ns['PROJECTOR_PIN'])
    parse_rows = runpy.run_path(str(prior))['rows']
    tools = VIS / 'hanna-sol61-serial-20261130/poetry-rating-tools'
    acquired = tools / 'acquisition-01'
    source = load(acquired / 'acquired.json', ns['ACQ_PIN'])
    if len(source['records']) != 51 or {x['participant_id'] for x in source['records']} != ns['BEHAVIORAL']:
        raise ValueError('Reader membership differs')
    rating_file = tools / 'ratings.py'
    checked(rating_file, ns['RATINGS_PIN'])
    ratings = SimpleNamespace(**runpy.run_path(str(rating_file)))
    projected, diagnostics, used, dispositions = ns['project'](
        plan, source['records'], ratings.identity_index(), ratings, parse_rows, acquired)
    if (projected != reference['case_means'] or dict(diagnostics) != reference['source_identity_diagnostics']
            or used != reference['distinct_readers_with_usable_ratings']):
        raise ValueError('Reader projection differs from previously frozen means')
    values = {key: obs[0][1] for key, obs in dispositions.items()
              if obs and len(set(obs)) == 1 and obs[0][0] == 'valid'}
    cases = plan['cases']
    predictions = {r['case_id']: r for r in pred['rows']}
    if len(predictions) != 27 or any(c['case_id'] not in predictions for c in cases):
        raise ValueError('Prediction membership differs')
    # Decimal scores are converted to exact fractions for direction comparisons.
    from fractions import Fraction
    methods = {}
    for case in cases:
        row = predictions[case['case_id']]
        if any(row[k]['score'] is None for k in ('cwr', 'direct', 'sensory')):
            raise ValueError('Common prediction support differs')
        methods[case['item_id']] = {k: Fraction(str(row[k]['score'])) for k in ('cwr', 'direct')}
    readers = sorted(ns['BEHAVIORAL'])
    pair_indices = list(combinations(range(len(cases)), 2))
    valid = np.zeros((len(readers), len(pair_indices)), dtype=np.float64)
    margin = np.zeros_like(valid)
    for ri, reader in enumerate(readers):
        for pi, (i, j) in enumerate(pair_indices):
            a, b = cases[i]['item_id'], cases[j]['item_id']
            x, y = values.get((a, reader)), values.get((b, reader))
            if x is None or y is None or not (truth := sign(x, y)):
                continue
            # The published equal-reader cohort also required at least two
            # comparable peers; retain that same eligibility, without resampling peers.
            if sum(p != reader and (a, p) in values and (b, p) in values for p in readers) < 2:
                continue
            valid[ri, pi] = 1
            def credit(method):
                direction = sign(methods[a][method], methods[b][method])
                return 1 if direction == 0 else 2 if direction == truth else 0
            margin[ri, pi] = credit('direct') - credit('cwr')
    n = valid.sum(axis=1)
    if not np.all(n > 0) or int(n.sum()) != previous['pooled']['cwr']['n']:
        raise ValueError('Existing eligible strict pairs differ')
    point = float(np.mean(margin.sum(axis=1) / (2 * n)))
    expected = previous['equal_reader_credit']['direct'] - previous['equal_reader_credit']['cwr']
    if abs(point - expected) > 1e-12:
        raise ValueError('Existing equal-reader point estimate differs')
    left = np.array([p[0] for p in pair_indices])
    right = np.array([p[1] for p in pair_indices])
    rng = np.random.default_rng(SEED)
    draws, omitted_weights, undefined = [], [], 0
    for start in range(0, N_DRAWS, 200):
        batch = min(200, N_DRAWS - start)
        poem_counts = rng.multinomial(len(cases), [1 / len(cases)] * len(cases), batch)
        reader_counts = rng.multinomial(len(readers), [1 / len(readers)] * len(readers), batch)
        pair_weights = (poem_counts[:, left] * poem_counts[:, right]).astype(np.float64)
        denominator = pair_weights @ valid.T
        numerator = pair_weights @ margin.T
        included = denominator > 0
        effective = reader_counts * included
        total = effective.sum(axis=1)
        omitted_weights.extend((len(readers) - total).astype(int).tolist())
        for k in range(batch):
            if total[k] == 0:
                undefined += 1
                continue
            ratio = np.divide(numerator[k], 2 * denominator[k], out=np.zeros(len(readers)), where=included[k])
            draws.append(float(np.dot(effective[k], ratio) / total[k]))
    draws.sort()
    interval = [draws[int(.025 * (len(draws) - 1))], draws[int(.975 * (len(draws) - 1))]] if draws else None
    result = {'policy': 'imagery_crossed_reader_poem_bootstrap_v1', 'plan_sha256': PLAN,
              'predictions_sha256': PRED, 'reader_means_sha256': REF, 'previous_aggregate_sha256': PREVIOUS,
              'poems': len(cases), 'readers': len(readers), 'strict_common_reader_pair_slots': int(n.sum()),
              'estimand': 'equal-reader direct vividness minus CWR imagery ordering credit',
              'point_difference': point, 'bootstrap_percentile_95': interval,
              'draws_requested': N_DRAWS, 'valid_draws': len(draws), 'undefined_draws': undefined,
              'draws_with_omitted_sampled_reader_weight': sum(x > 0 for x in omitted_weights),
              'maximum_omitted_reader_weight': max(omitted_weights, default=0),
              'seed': SEED, 'numpy_version': np.__version__,
              'limitations': ['Post-hoc reweighting of previously observed readers and poems, with fixed model outputs.',
                              'Not an independent confirmation, model-repeatability interval, or correction for nonrandom missingness.',
                              'Unmodeled poem/author/block dependence and source/population selection limit interval interpretation.',
                              'Leave-one-reader-out peer comparator is not recalculated by this analysis.',
                              'Individual ratings, participant identities and source text are not included.']}
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as out:
        out.write(raw)
    print(json.dumps({'sha256': sha256(raw).hexdigest(), 'point_difference': point,
                      'bootstrap_percentile_95': interval, 'valid_draws': len(draws),
                      'undefined_draws': undefined, 'draws_with_omission': sum(x > 0 for x in omitted_weights)}))


if __name__ == '__main__':
    main()
