"""Summarize matched saved predictions, without reading reference ratings."""
import hashlib
import json
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

PIN = 'aa8b9ee3d327658a1cad22c50e0be29245b1f9dd221fe0e05cecda092435b7af'
AXES = ('interestingness','storyness','fluency','consistency','clarity','meaning')

def describe(values, low, high):
    counts = Counter(values)
    return {'n':len(values), 'exact_floor':counts[low], 'exact_ceiling':counts[high],
            'near_floor':sum(x <= low+(high-low)/10 for x in values),
            'near_ceiling':sum(x >= high-(high-low)/10 for x in values),
            'distinct':len(counts), 'tied_pairs':sum(n*(n-1)//2 for n in counts.values())}

raw=Path(sys.argv[1]).read_bytes()
if hashlib.sha256(raw).hexdigest()!=PIN: raise ValueError('Unexpected prediction freeze')
cases=json.loads(raw,parse_float=Decimal)['cases']
if len(cases)!=12 or len({c['source_id'] for c in cases})!=12: raise ValueError('Unexpected membership')
cwr=[]; direct={a:[] for a in AXES}
for case in cases:
    c,d=case['cwr'],case['direct']
    if (c['state'],c['status'],c['hard_gate_status'],d['state']) != ('admitted','SCORED','VALID','admitted'):
        raise ValueError('Unadmitted prediction')
    x=Decimal(c['value'])
    if not x.is_finite() or not 0<=x<=100 or set(d['scores'])!=set(AXES): raise ValueError('Invalid score')
    cwr.append(x)
    for axis in AXES:
        value=d['scores'][axis]
        if type(value) is not int or not 1<=value<=5: raise ValueError('Invalid direct score')
        direct[axis].append(Decimal(value))
result={'policy':'shared_character_matched_scale_counts_v1','prediction_freeze_sha256':PIN,
        'cwr_0_100':describe(cwr,Decimal(0),Decimal(100)),
        'direct_1_5':{axis:describe(values,Decimal(1),Decimal(5)) for axis,values in direct.items()},
        'limits':'Same 12 selected development stories; prediction pairs are dependent; no reference ratings read.'}
sys.stdout.buffer.write((json.dumps(result,indent=2,sort_keys=True)+'\n').encode('utf8'))
