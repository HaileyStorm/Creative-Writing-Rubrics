"""Freeze a post-hoc structure-and-causality feature without reading references."""
from decimal import Decimal
import hashlib, json, os
from pathlib import Path
R=Path(__file__).resolve().parent
P='324257298df306a14e57b62326457fbaf2a58c3ec3ffd849c5d74046ab04b236'
D='4cf9547905019116b559b2c062c0be964dfc1e7dd10440b5c28a5dd9e0d16ded'
def checked(path,pin):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Input differs')
    return raw
source=json.loads(checked(R/'predictions-continuation-v1.private.json',P))
checked(R/'STRUCTURE-CAUSALITY-DEVELOPMENT.md',D)
if len(source['cases'])!=15:raise ValueError('Scope differs')
result=[];available=0
for case in source['cases']:
    plots=[]
    for p in case['plots']:
        s=p['score'];domains={d['domain_id']:d for d in s['domains']}
        x,y=domains['skeleton'],domains['causality']
        if (x['nominal_points'],y['nominal_points'])!=(24.0,18.0):raise ValueError('Weights differ')
        value=None;coverage=None
        if s['hard_gate_status']=='VALID' and x['active'] and y['active']:
            if x['coverage'] is not None and y['coverage'] is not None:
                coverage=(Decimal(str(x['coverage']))*24+Decimal(str(y['coverage']))*18)/42
                if abs(coverage-Decimal('.9'))<=Decimal('.00015'):
                    coverage=None
                elif coverage>=Decimal('.9') and x['score']['observed'] is not None and y['score']['observed'] is not None:
                    value=(Decimal(str(x['score']['observed']))+Decimal(str(y['score']['observed'])))/42
                    if not 0<=value<=1:raise ValueError('Invalid feature')
        if value is not None:available+=1
        plots.append({'side':p['side'],'value':str(value) if value is not None else None})
    if [p['side'] for p in plots]!=['a','b']:raise ValueError('Order differs')
    result.append({'ordinal':case['ordinal'],'source_id':case['source_id'],'plots':plots})
out={'policy':'doc_outline_structure_causality_v1','source_sha256':P,'design_sha256':D,
     'reference_values_opened_for_calculation':False,'cases':result}
raw=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
with (R/'structure-causality-freeze.private.json').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'outlines_available':available,'planned_outlines':30}))
