"""Compare the fixed development feature with selected Q1 references."""
from collections import Counter
from decimal import Decimal
import hashlib, json, os
from pathlib import Path
R=Path(__file__).resolve().parent
PINS={'structure-causality-freeze.private.json':'c08cb6f6dde5bb04d6c6543c22319b7d356687f7b2981e05234982d9a7c1ac7c',
      'predictions-continuation-v1.private.json':'324257298df306a14e57b62326457fbaf2a58c3ec3ffd849c5d74046ab04b236',
      'references-continuation-v1.private.json':'e53ceeee4805b650d447aec3f82ae0e432dea8c2d8dc9a051bf55eaa02f71f66'}
def load(name):
    raw=(R/name).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PINS[name]:raise ValueError('Input differs')
    return json.loads(raw)
feature=load('structure-causality-freeze.private.json');pred=load('predictions-continuation-v1.private.json');refs=load('references-continuation-v1.private.json')
if any(len(x['cases'])!=15 for x in (feature,pred,refs)):raise ValueError('Scope differs')
availability=Counter();all_feature=Counter();common={m:Counter() for m in ('feature','direct','length')}
def add(counter,value,reference):
    counter['tie' if value==0 else 'agree' if value==reference else 'opposite']+=1
def direct_choice(x,reverse):
    if x=='first_plot':return -1 if reverse else 1
    if x=='second_plot':return 1 if reverse else -1
    if x in ('both_good','both_bad'):return 0
    raise ValueError('Invalid direct choice')
for f,p,r in zip(feature['cases'],pred['cases'],refs['cases'],strict=True):
    if len({(x['ordinal'],x['source_id']) for x in (f,p,r)})!=1:raise ValueError('Selection differs')
    x,y=(z['value'] for z in f['plots'])
    order=None if x is None or y is None else (Decimal(x)>Decimal(y))-(Decimal(x)<Decimal(y))
    availability['feature_pair_available' if order is not None else 'feature_pair_missing']+=1
    ref={'Plot A':1,'Plot B':-1}.get(r['q1'])
    if ref is None:availability['reference_tie_or_missing']+=1;continue
    availability['strict_reference']+=1
    if order is not None:add(all_feature,order,ref)
    else:availability['strict_reference_feature_missing']+=1
    a,b=p['direct']
    if (a['order'],b['order'])!=('forward','reverse'):raise ValueError('Direct order differs')
    da=direct_choice(a['choice'],False);db=direct_choice(b['choice'],True)
    if da!=db:availability['strict_reference_direct_discordant']+=1
    if order is None or da!=db:continue
    length=(p['plots'][0]['words']>p['plots'][1]['words'])-(p['plots'][0]['words']<p['plots'][1]['words'])
    for name,val in [('feature',order),('direct',da),('length',length)]:add(common[name],val,ref)
def pack(c):
    n=c['agree']+c['tie']+c['opposite']
    return {'agree':c['agree'],'tie':c['tie'],'opposite':c['opposite'],'n':n,'credit':(c['agree']+.5*c['tie'])/n if n else None}
out={'policy':'doc_outline_structure_causality_development_v1','input_sha256':PINS,
     'availability':dict(availability),'feature_all_strict':pack(all_feature),
     'common_strict':{name:pack(c) for name,c in common.items()},
     'limitations':'Post-hoc feature using saved full-rubric judgments and previously opened reference aggregate; small, selected, single-reader pairs with possible shared readers. Not a standalone prompt, independently confirmed improvement or canonical score.'}
raw=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
with (R/'structure-causality-development.json').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'availability':out['availability'],'feature':out['feature_all_strict'],'common':out['common_strict']}))
