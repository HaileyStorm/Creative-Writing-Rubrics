"""Independent pair recount of the frozen CoheSentia comparison."""
import hashlib
import json
from fractions import Fraction
from pathlib import Path

R = Path(__file__).resolve().parent
PRED = '68f97e64e4d0885867ef27f8208e3955067a3dcef6f2ce5fd841dd7e039eea3c'
REF = '3fa14cf5ae07e7d1ea068373a3dd6b739cddff7a638aeea68b7132fb96d417ae'
ANALYSIS = '51734a655d157c72a89091d58aa176d9f2b1ae823955979ca5b36d6a2f538f9b'


def load(name, expected):
    raw = (R / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Input digest mismatch: ' + name)
    return json.loads(raw)

p = load('predictions-v1.private.json', PRED)['cases']
r = load('references-v1.private.json', REF)['cases']
a = load('analysis-v1.json', ANALYSIS)
if len(p) != 32 or len(r) != 32:
    raise ValueError('Unexpected number of records')
for i in range(32):
    if any(p[i][k] != r[i][k] for k in ('ordinal', 'sourceKey', 'storyID')):
        raise ValueError('Identity mismatch')

output = {}
for dimension in ('holistic', 'incremental'):
    human_ties = 0
    counts = {x: {'correct': 0, 'tie': 0, 'opposite': 0}
              for x in ('candidate', 'direct', 'direct_then_words', 'canonical', 'projection', 'words')}
    for i in range(32):
        if r[i][dimension]['state'] != 'accepted':
            raise ValueError('Unexpected missing reference')
        for j in range(i + 1, 32):
            h1, h2 = r[i][dimension]['consensus'], r[j][dimension]['consensus']
            if h1 == h2:
                human_ties += 1
                continue
            hi = i if h1 > h2 else j
            lo = j if h1 > h2 else i
            def value(k, method):
                x = p[k]
                if method == 'candidate': return (x['direct'], Fraction(x['cwr']['confidence_projection']))
                if method == 'direct_then_words': return (x['direct'], x['words'])
                if method == 'canonical': return Fraction(str(x['cwr']['canonical']))
                if method == 'projection': return Fraction(x['cwr']['confidence_projection'])
                return x[method]
            for method in counts:
                x, y = value(hi, method), value(lo, method)
                counts[method]['correct' if x > y else 'opposite' if x < y else 'tie'] += 1
    strict = 496 - human_ties
    for method, count in counts.items():
        prior = a[dimension]['methods'][method]
        if count != {k: prior[k] for k in ('correct', 'tie', 'opposite')} or sum(count.values()) != strict:
            raise ValueError('Partition mismatch: ' + dimension + '/' + method)
    if strict != a[dimension]['strict_pairs'] or human_ties != a[dimension]['human_ties']:
        raise ValueError('Human denominator mismatch: ' + dimension)
    delta = Fraction(2 * counts['candidate']['correct'] + counts['candidate']['tie']
                     - 2 * counts['direct']['correct'] - counts['direct']['tie'], 2 * strict)
    output[dimension] = {'strict_pairs': strict, 'human_ties': human_ties, 'counts': counts,
                         'candidate_minus_direct_exact': str(delta), 'at_least_two_hundredths': delta >= Fraction(1, 50)}

if output['holistic']['at_least_two_hundredths'] or a['holistic']['screen'] != 'fail':
    raise ValueError('Primary threshold mismatch')
raw = (json.dumps(output, sort_keys=True, indent=2) + '\n').encode()
with (R / 'independent-recount-v1.json').open('xb') as f:
    f.write(raw)
print(json.dumps({'sha256': hashlib.sha256(raw).hexdigest(), 'holistic_strict': output['holistic']['strict_pairs'],
                  'holistic_delta_exact': output['holistic']['candidate_minus_direct_exact'], 'screen': 'fail'}))
