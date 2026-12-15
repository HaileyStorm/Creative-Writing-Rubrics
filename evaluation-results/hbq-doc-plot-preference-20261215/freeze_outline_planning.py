"""Freeze a broader post-hoc outline feature without reading human references."""
from decimal import Decimal
import hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent
P='324257298df306a14e57b62326457fbaf2a58c3ec3ffd849c5d74046ab04b236'
D='e333ad00e3b3b87c0a15616e103d4042e9e684629d8f9fcda9849bf2621bc683'
def checked(path,pin):
 raw=path.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Input differs')
 return raw
source=json.loads(checked(R/'predictions-continuation-v1.private.json',P))
checked(R/'OUTLINE-PLANNING-DEVELOPMENT.md',D)
if len(source['cases'])!=15:raise ValueError('Scope differs')
points={'task':8,'skeleton':24,'causality':18,'arcs':14};omit='op.outline.coarse_outline.proportion'
result=[];available=0;pair_count=0
for case in source['cases']:
 plots=[]
 for p in case['plots']:
  s=p['score'];domains={d['domain_id']:d for d in s['domains']};total=Decimal();earned=Decimal();valid=s['hard_gate_status']=='VALID';parts=[]
  for name,nominal in points.items():
   d=domains[name]
   if d['nominal_points']!=nominal or not d['active'] or d['score']['observed'] is None:valid=False;continue
   seen=[q for q in d['questions'] if q['question_id']==omit]
   if name=='skeleton' and (len(seen)!=1 or seen[0]['verdict']!='CANNOT_ASSESS'):raise ValueError('Omitted question differs')
   assessed=unknown=Decimal()
   for q in d['questions']:
    if q['question_id']==omit:continue
    w=Decimal(str(q['weight']))
    if q['verdict'] in ('YES','NO'):assessed+=w
    elif q['verdict']=='CANNOT_ASSESS':unknown+=w
    elif q['verdict']!='NOT_APPLICABLE':raise ValueError('State differs')
   if not assessed+unknown:valid=False;continue
   total+=nominal;earned+=nominal*assessed/(assessed+unknown);parts.append(Decimal(str(d['score']['observed'])))
  value=None
  if valid and total==64:
   cov=earned/total
   if cov>=Decimal('.9') and abs(cov-Decimal('.9'))>Decimal('.00015'):
    value=sum(parts)/64
    if not 0<=value<=1:raise ValueError('Feature outside supported range')
  available+=value is not None
  plots.append({'side':p['side'],'value':str(value) if value is not None else None})
 if [q['side'] for q in plots]!=['a','b']:raise ValueError('Order differs')
 pair_count+=all(q['value'] is not None for q in plots)
 result.append({'ordinal':case['ordinal'],'source_id':case['source_id'],'plots':plots})
out={'policy':'doc_outline_planning_feature_v1','source_sha256':P,'design_sha256':D,'reference_values_opened_for_calculation':False,'cases':result}
raw=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
with (R/'outline-planning-freeze.private.json').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'available_outlines':available,'available_pairs':pair_count}))
