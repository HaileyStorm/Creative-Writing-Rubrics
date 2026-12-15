"""Exploratory matched pair decomposition on previously opened CoheSentia labels."""
import hashlib
import json
import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

PINS = {
    'predictions-v1.private.json': '4ebd9c4b3eed0b2a8e71425caf0e00614314c68d1ea70a39edf62048e8ae47e6',
    'references-v1.private.json': '81b55120a400ad64035c8c8507bf92780b6366a4c36d693243aa2d9343239652',
    'prepared-v1/plan.json': 'f4dc18b91bd2d416c4af6737735495f2ecbe221b3bc2f010b03694493e4a3c47',
}

def load(source, relative):
    raw = (source / relative).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[relative]:
        raise ValueError('source changed: ' + relative)
    return json.loads(raw)

def sign(n):
    return (n > 0) - (n < 0)

def describe(rows, target):
    counts = {name: {method: Counter() for method in ('canonical', 'projection', 'direct', 'words')}
              for name in ('all', 'canonical_ceiling_tie', 'canonical_other_tie', 'canonical_strict_correct', 'canonical_strict_wrong')}
    human_ties = 0
    for a, b in combinations(rows, 2):
        ref = sign(a[target] - b[target])
        if not ref:
            human_ties += 1
            continue
        c = sign(a['canonical'] - b['canonical'])
        group = ('canonical_ceiling_tie' if not c and a['canonical'] == 100 else
                 'canonical_other_tie' if not c else
                 'canonical_strict_correct' if c == ref else 'canonical_strict_wrong')
        for method in ('canonical', 'projection', 'direct', 'words'):
            d = sign(a[method] - b[method])
            label = 'tie' if not d else 'correct' if d == ref else 'wrong'
            counts['all'][method][label] += 1
            counts[group][method][label] += 1
    result = {}
    for group, methods in counts.items():
        totals = {sum(value.values()) for value in methods.values()}
        if len(totals) != 1:
            raise ValueError('mismatched pair denominator')
        n = totals.pop()
        result[group] = {'strict_pairs': n, 'methods': {m: {'correct': d['correct'], 'tie': d['tie'], 'wrong': d['wrong'],
                    'credit': float(Fraction(2*d['correct'] + d['tie'], 2*n)) if n else None}
                    for m, d in methods.items()}}
    if sum(result[k]['strict_pairs'] for k in result if k != 'all') != result['all']['strict_pairs']:
        raise ValueError('pair partition mismatch')
    return {'matched_cases': len(rows), 'human_ties': human_ties, 'groups': result}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', required=True, type=Path, help='Retained private CoheSentia study directory')
    parser.add_argument('--output', required=True, type=Path, help='New aggregate-only output directory')
    args = parser.parse_args()
    pred, ref, plan = (load(args.source, name) for name in PINS)
    if pred['plan_sha256'] != PINS['prepared-v1/plan.json'] or ref['prediction_sha256'] != PINS['predictions-v1.private.json']:
        raise ValueError('freeze binding mismatch')
    rows = []
    for i, (p, r, z) in enumerate(zip(pred['rows'], ref['rows'], plan['cases'], strict=True), 1):
        if any(x['ordinal'] != i for x in (p, r, z)) or p['sourceKey'] != r['sourceKey'] or r['sourceKey'] != z['sourceKey'] or p['storyID'] != r['storyID'] or r['storyID'] != z['storyID']:
            raise ValueError('identity mismatch')
        if any(r[k]['state'] != 'accepted' for k in ('holistic', 'incremental')):
            raise ValueError('missing accepted reference')
        rows.append({'canonical': Fraction(str(p['cwr']['canonical'])), 'projection': Fraction(p['cwr']['confidence_projection']),
                     'direct': Fraction(p['direct']), 'words': p['words'],
                     'holistic': r['holistic']['consensus'], 'incremental': r['incremental']['consensus']})
    if len(rows) != 49:
        raise ValueError('unexpected cohort size')
    result = {name: describe(rows, name) for name in ('holistic', 'incremental')}
    if result['holistic']['groups']['all']['strict_pairs'] != 815 or result['holistic']['groups']['all']['methods']['canonical'] != {'correct': 649, 'tie': 93, 'wrong': 73, 'credit': 0.8533742331288343}:
        raise ValueError('prior aggregate mismatch')
    data = {'policy': 'cohesentia_tie_diagnostic_v1', 'source_sha256': PINS,
            'analysis_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'results': result,
            'limitations': 'Post-hoc decomposition of an already exposed, small, single-source cohort. Groups are defined by the canonical score and observed human ordering; pair observations share stories. These are not causal effects, independent samples, or a prospective candidate test.'}
    args.output.mkdir(exist_ok=False)
    raw = (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with (args.output / 'aggregate.json').open('xb') as f:
        f.write(raw)
    print(json.dumps({'aggregate_sha256': hashlib.sha256(raw).hexdigest(), 'results': result}))

if __name__ == '__main__':
    main()
