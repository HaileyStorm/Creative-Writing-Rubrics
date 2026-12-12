"""Bound matched TTCW pair directions under two fixed ballot perturbations."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import runpy
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
import argparse
parser = argparse.ArgumentParser(description='Recompute the retained aggregate from separately supplied private sources.')
for name in ('helper', 'labels', 'features', 'prior-plan', 'sampling-plan'):
    parser.add_argument('--' + name, type=Path, required=True)
args = parser.parse_args()
HELPER, LABELS, FEATURES = args.helper, args.labels, args.features
PINS = {'plan': '7c6084f42283927ebf3802259a99122f3958e6596c68ced7edd8517f3510eee8',
        'helper': '24f226aa15de35ee3e23fe4628712c80d6f510bc9c78e19c2106a49725000416',
        'labels': '1916ec27eaa8810a8427ed7000e2aefa3535fd2a33b2ae1d372cccdab3fc6516',
        'features': '4c68971294cdac2696cd39e4161c7cf02e764fe1741978661966aafd264aecf8'}

def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Input commitment differs: ' + path.name)
    return raw

def sign(a, b):
    return (a > b) - (a < b)

def credit(prediction, reference):
    return Fraction(1, 2) if not prediction or not reference else Fraction(int(prediction == reference))

read(args.prior_plan, PINS['plan'])
read(HELPER, PINS['helper'])
lex = runpy.run_path(str(HELPER))['Lexical'](read(LABELS, PINS['labels']))
raw = lex.raw
start = lex.white(0)
end = lex.skip(start)
if lex.white(end) != len(raw):
    raise ValueError('Unexpected source tail')
counts = {}
for bounds in lex.items((start, end)):
    fields = lex.fields(bounds)
    pass_id = lex.value(fields, 'pass_id')
    if not isinstance(pass_id, str):
        raise ValueError('Unexpected record identity')
    key = pass_id.rsplit('/', 1)[-1]
    if key in counts:
        raise ValueError('Duplicate reference identity')
    row = []
    for test in lex.items(fields['tests']):
        entry = lex.fields(test)
        index = lex.value(entry, 'ttcw_idx')
        if type(index) is not int or index != len(row) + 1:
            raise ValueError('Unexpected criterion order')
        votes = [raw[a:b] for a, b in lex.items(entry['verdicts'])]
        if len(votes) != 3 or any(v not in (b'"YES"', b'"NO"') for v in votes):
            raise ValueError('Unexpected ballot tokens')
        row.append(votes.count(b'"YES"'))
    if len(row) != 14:
        raise ValueError('Unexpected criterion count')
    counts[key] = row
if len(counts) != 36:
    raise ValueError('Unexpected reference population')

features = json.loads(read(FEATURES, PINS['features']))
if features['contains_story_text_or_quotes'] is not False:
    raise ValueError('Unexpected feature scope')
rows = {row['story_id']: row for row in features['features_and_existing_targets']}
ids = features['cohort_membership']['all_five_28']
if len(rows) != 29 or len(ids) != 28 or len(set(ids)) != 28 or not set(ids) <= rows.keys() or not set(ids) <= counts.keys():
    raise ValueError('Unexpected matched cohort')


PINS['sampling_plan'] = 'd650f31c9d8aa09370e7afd1d62e659182fc1c65f3d610a6a529e36701df9bf0'
PINS['distribution'] = 'b3ce4ea33e9edf4b221a01fa6b780832245d845e066c47f986bc719d1ec1d004'
read(args.sampling_plan, PINS['sampling_plan'])
read(HERE / 'ballot_distribution.py', PINS['distribution'])
dist = runpy.run_path(str(HERE / 'ballot_distribution.py'))
groups = defaultdict(list)
for key in ids:
    row = rows[key]
    if not math.isclose(float(Fraction(sum(counts[key]), 42)), float(row['expert_mean']), abs_tol=1e-9):
        raise ValueError('Existing expert mean not reproduced')
    groups[row['plot']].append(key)

def prediction(row, method):
    if method == 'ttr':
        t = row['TTR_rational']
        return Fraction(t['numerator'], t['denominator'])
    return row['saved_scores'][method]

methods = ('hbq', 'ttcw14', 'ttr')
pooled = {m: Fraction() for m in methods}
plot_sums = {m: [] for m in methods}
original = {m: Fraction() for m in methods}
ref_mass = Counter()
reference_ties = 0
pairs = 0
for group in groups.values():
    gp = {m: Fraction() for m in methods}
    n = 0
    for a, b in combinations(group, 2):
        n += 1
        pairs += 1
        ref = sign(sum(counts[a]), sum(counts[b]))
        reference_ties += ref == 0
        probability = dist['pair_direction'](counts[a], counts[b])
        if ref:
            ref_mass['same'] += probability[ref]
            ref_mass['opposite'] += probability[-ref]
            ref_mass['tie'] += probability[0]
        else:
            ref_mass['original_tie'] += 1
        for method in methods:
            pred = sign(prediction(rows[a], method), prediction(rows[b], method))
            c = dist['expected_credit'](pred, probability)
            gp[method] += c
            pooled[method] += c
            original[method] += credit(pred, ref)
    if n:
        for method in methods:
            plot_sums[method].append(gp[method] / n)
if pairs != 22:
    raise ValueError('Unexpected matched pair population')
result = {'policy': 'ttcw_hypothetical_one_ballot_per_criterion_v1',
          'source_pins': PINS, 'stories': len(ids), 'plots_with_pairs': len(plot_sums['hbq']),
          'pairs': pairs, 'original_reference_ties': reference_ties,
          'mean_reference_direction_probability': {k: float(v / (pairs - reference_ties)) for k, v in ref_mass.items() if k != 'original_tie'},
          'methods': {m: {'original_reference_pooled_credit': float(original[m] / pairs),
                          'sampled_reference_pooled_expected_credit': float(pooled[m] / pairs),
                          'sampled_reference_equal_plot_expected_credit': float(sum(plot_sums[m], Fraction()) / len(plot_sums[m]))}
                      for m in methods},
          'limitations': ['Hypothetical independent per-story, per-criterion slot sampling is not leave-one-expert-out or a human ceiling.',
                          'Post-hoc selected development stories, plots and ballot slots are dependent; no confidence or population inference.',
                          'Saved method predictions and historical provenance are not new independent judgments or human validation.',
                          'Tie handling awards half credit; expected credits are descriptive and do not establish truth or promotion.']}
raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
sys.stdout.buffer.write(raw)
