"""Count whether saved score bounds give strict orders, without changing status."""
import collections, hashlib, json
from pathlib import Path
R=Path(__file__).resolve().parent
def load(name, pin):
    raw=(R/name).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=pin: raise ValueError('Input changed')
    return json.loads(raw)
p=load('predictions-continuation-v1.private.json','324257298df306a14e57b62326457fbaf2a58c3ec3ffd849c5d74046ab04b236')
r=load('references-continuation-v1.private.json','e53ceeee4805b650d447aec3f82ae0e432dea8c2d8dc9a051bf55eaa02f71f66')
c=collections.Counter(); gaps=[]
for a,b in zip(p['cases'],r['cases'],strict=True):
    if (a['ordinal'],a['source_id'])!=(b['ordinal'],b['source_id']): raise ValueError('Identity differs')
    x,y=(z['score'] for z in a['plots'])
    if x['hard_gate_status']!='VALID' or y['hard_gate_status']!='VALID':
        c['invalid_or_unresolved_gate']+=1; continue
    xl,xu=x['final_score']['lower'],x['final_score']['upper']
    yl,yu=y['final_score']['lower'],y['final_score']['upper']
    if any(v is None for v in (xl,xu,yl,yu)): c['bounds_missing']+=1;continue
    direction=1 if xl>yu else -1 if yl>xu else 0
    if direction: gaps.append(xl-yu if direction==1 else yl-xu)
    c['strict_bounds_order' if direction else 'overlapping_bounds']+=1
    ref={'Plot A':1,'Plot B':-1}.get(b['q1'])
    if ref is not None:
        c['strict_reference_pairs']+=1
        c['strict_reference_no_order' if direction==0 else 'strict_reference_agree' if direction==ref else 'strict_reference_oppose']+=1
    else: c['reference_ties_or_missing']+=1
result={'policy':'doc_plot_interval_sensitivity_v1','prediction_sha256':'324257298df306a14e57b62326457fbaf2a58c3ec3ffd849c5d74046ab04b236','reference_sha256':'e53ceeee4805b650d447aec3f82ae0e432dea8c2d8dc9a051bf55eaa02f71f66','counts':c,'minimum_nonoverlap_gap':min(gaps) if gaps else None}
raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
with (R/'interval-sensitivity.json').open('xb') as f:f.write(raw)
print(json.dumps(result,sort_keys=True))
