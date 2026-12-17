"""Aggregate previously scored poem-pair results by source type and block."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ANALYZER = 'c294067f316cdd85679823a05f3edfcee4bacdf6f11e4298790080cd663928da'
PLAN = '1853f3634f7e4296622dcc8f4829b61310389c5880c290fd4f5ee88ff8350270'
PRED = '939f59370272f692ab37552877f92d1576d2d6e86cd432c7b62c2bb93d690d69'

def read(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError('Input digest changed: ' + path.name)
    return data

def sign(a, b):
    return (a > b) - (a < b)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study-dir', type=Path, required=True)
    parser.add_argument('--visualization-root', type=Path, required=True)
    parser.add_argument('--source-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    ROOT = args.study_dir.resolve(strict=True)
    VIS = args.visualization_root.resolve(strict=True)
    SOURCE = args.source_dir.resolve(strict=True)
    source = read(SOURCE / 'confidence_sensitivity.py', ANALYZER).decode('utf-8')
    seam = '    counts = {k: Counter() for k in ("canonical", "confidence", "direct", "words")}\n'
    if source.count(seam) != 1:
        raise ValueError('Source seam changed')
    ns = {'__name__': 'retained_confidence_analysis', '__file__': str(SOURCE / 'confidence_sensitivity.py')}
    exec(compile(source.replace(seam, '    return rows\n' + seam), ns['__file__'], 'exec'), ns)
    old_argv = sys.argv
    try:
        sys.argv = ['confidence_sensitivity.py', '--study-dir', str(ROOT), '--live-dir',
                    str(VIS / 'poetry-sensory-reader-20261216/live-v1'), '--output', str(HERE / 'unused.json')]
        rows = ns['main']()
    finally:
        sys.argv = old_argv
    plan = json.loads(read(VIS / 'poetry-sensory-reader-20261216/prepared-v1/plan.json', PLAN))
    pred = json.loads(read(ROOT / 'predictions-v1.private.json', PRED))
    cases = plan['cases']
    if len(rows) != 27 or [r['case_id'] for r in pred['rows']] != [r['case_id'] for r in cases]:
        raise ValueError('Case order mismatch')
    names = ('canonical', 'confidence', 'direct', 'words')
    partitions = {label: {m: Counter() for m in names} for label in
                  ('all', 'same_type', 'different_type', 'same_type_and_block')}
    for i, j in combinations(range(len(rows)), 2):
        a, b = rows[i], rows[j]
        truth = sign(a['reader'], b['reader'])
        if not truth:
            raise ValueError('Unexpected reader-mean tie')
        labels = ['all', 'same_type' if cases[i]['type'] == cases[j]['type'] else 'different_type']
        if (cases[i]['type'], cases[i]['block']) == (cases[j]['type'], cases[j]['block']):
            labels.append('same_type_and_block')
        for method in names:
            direction = sign(a[method], b[method])
            result = 'tie' if not direction else 'agree' if direction == truth else 'oppose'
            for label in labels:
                partitions[label][method][result] += 1
    expected = {'canonical': (25,325,1), 'confidence': (242,2,107),
                'direct': (162,104,85), 'words': (166,47,138)}
    if any(tuple(partitions['all'][m][k] for k in ('agree','tie','oppose')) != expected[m] for m in names):
        raise ValueError('Published full-pair partition did not reproduce')
    result = {}
    for label, methods in partitions.items():
        out = {}
        for method, counts in methods.items():
            agree, ties, oppose = (counts[k] for k in ('agree','tie','oppose'))
            n = agree + ties + oppose
            out[method] = {'agree': agree, 'tie': ties, 'oppose': oppose,
                           'pairs': n, 'credit': float(Fraction(2*agree+ties, 2*n)) if n else None}
        result[label] = out
    if any(result['same_type'][m]['pairs'] + result['different_type'][m]['pairs'] != 351 for m in names):
        raise ValueError('Type partition did not reconcile')
    output = {'policy':'poetry_confidence_source_type_sensitivity_v1', 'cases':27,
              'protocol_sha256':sha256((HERE / 'confidence-type-protocol.md').read_bytes()).hexdigest(),
              'source_analyzer_sha256':ANALYZER, 'plan_sha256':PLAN, 'predictions_sha256':PRED,
              'partitions':result, 'limits':['Post-hoc selected, exposed cohort; same poems/readers recur.',
              'Source group labels do not establish causality or identical contexts.',
              'Reported confidence is not a calibrated probability.']}
    raw = (json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as f:
        f.write(raw)
    print('aggregate_sha256', sha256(raw).hexdigest())
    print(json.dumps(result, sort_keys=True))

if __name__ == '__main__':
    main()
