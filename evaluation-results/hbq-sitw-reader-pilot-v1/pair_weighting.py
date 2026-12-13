"""Pair-weighted sensitivity from the completed pilot's saved group outcomes."""
from fractions import Fraction
import hashlib
import json
import math
import sys
from pathlib import Path

if len(sys.argv) != 3:
    raise SystemExit('usage: python pair_weighting.py <private-analysis.json> <new-output.json>')
SOURCE = Path(sys.argv[1])
EXPECTED = '9fbf8b7937612a70a9e74d37c1684ad29b30f0d684c106ba7feef25e8cc4b343'
METHODS = ('cwr', 'direct', 'words')
raw = SOURCE.read_bytes()
if hashlib.sha256(raw).hexdigest() != EXPECTED:
    raise ValueError('saved analysis mismatch')
source = json.loads(raw)
result = {}
for name, axis in source['axes'].items():
    groups = [g for g in axis['groups'].values() if g['common_evaluable_pairs'] > 0]
    if len(groups) != axis['groups_with_evaluable_pairs']:
        raise ValueError('group count mismatch')
    n = sum(g['common_evaluable_pairs'] for g in groups)
    row = {'evaluable_pairs': n, 'groups': len(groups), 'methods': {}}
    for method in METHODS:
        totals = [0, 0, 0]
        equal = []
        for g in groups:
            m = g['methods'][method]
            counts = [m[k] for k in ('matches', 'opposes', 'ties')]
            if any(type(x) is not int or x < 0 for x in counts) or sum(counts) != g['common_evaluable_pairs']:
                raise ValueError('invalid outcome partition')
            totals = [a+b for a,b in zip(totals, counts)]
            credit = Fraction(2*counts[0]+counts[2], 2*sum(counts))
            if not math.isclose(float(credit), m['pair_credit'], rel_tol=0, abs_tol=1e-12):
                raise ValueError('saved group credit mismatch')
            equal.append(credit)
        if not math.isclose(float(sum(equal)/len(equal)), axis['equal_group_mean_credit'][method], rel_tol=0, abs_tol=1e-12):
            raise ValueError('saved equal-group result mismatch')
        row['methods'][method] = {'matches': totals[0], 'opposes': totals[1], 'ties': totals[2],
                                  'pair_weighted_credit': float(Fraction(2*totals[0]+totals[2], 2*n)),
                                  'equal_group_credit': float(sum(equal)/len(equal))}
    result[name] = row
out = {'policy': 'sitw_posthoc_pair_weighting_v1', 'source_analysis_sha256': EXPECTED, 'axes': result,
       'limitations': ['Selected previously exposed development sample; pair weighting and equal-group weighting answer different descriptive questions.',
       'Pairs share stories and prompt groups and may share readers; no confidence interval, independent replication or general ranking follows.',
       'Only retained group outcome counts are reaggregated; no new judgments or references are read.']}
target = Path(sys.argv[2])
with target.open('x', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, sort_keys=True, indent=2, allow_nan=False)
    f.write('\n')
print(json.dumps(result, sort_keys=True))
