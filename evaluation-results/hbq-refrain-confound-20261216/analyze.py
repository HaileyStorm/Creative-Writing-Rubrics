"""Compare verified economy and paired results on four synthetic pairs."""
import argparse,hashlib,json
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--study-dir',type=Path,required=True)
ap.add_argument('--economy-sha256',required=True)
ap.add_argument('--pairs-sha256',required=True)
ap.add_argument('--output',type=Path,required=True)
args=ap.parse_args(); here=args.study_dir
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(name,pin):
    raw=(here/name).read_bytes()
    if sha(raw)!=pin:raise ValueError('Changed input: '+name)
    return json.loads(raw)
mapping=read('mapping.private.json','408ef2a1c060d6cb119b3c76f74d097eac1b4c7ce373f4e11d07582a81ac7d2f')
control=read('controls.private.json','2289c6ac6d4abbc18e6c631779be4c67e65efedf2d12d522ae312bae3cb187fc')
plan=read('prepared-pairs/plan.json','e79fa0898862fbfc175aa6bf28f59a225c78833bfe3f0ca6a5ea2a2aa792c2f9')
economy=read('economy-predictions.private.json',args.economy_sha256)
paired=read('pair-predictions.private.json',args.pairs_sha256)
if (economy['run_status']!='completed' or economy['replayed_native_receipts']!=8 or economy['completed_cases']!=8 or
    paired['run_status']!='completed' or paired['native_receipts_replayed']!=8 or len(paired['rows'])!=8):raise ValueError('Incomplete receipt-verified run')
scores={r['sourceKey']:r['cwr'] for r in economy['rows']}
if set(scores)!=set(mapping):raise ValueError('Economy membership differs')
controls={r['id']:r for r in control['rows']}; outputs={(r['pair'],r['order']):r['choice'] for r in paired['rows']}
if set(controls)!=set(mapping) or len(outputs)!=8:raise ValueError('Control or pair membership differs')
summary=Counter(); evals=Counter(); lexical=Counter(); cross=Counter(); counterexample=[]; endpoints=Counter()
def value(x):
    if x is None:return None
    return Fraction(str(x))
for score in scores.values():
    v=value(score['canonical'])
    if v is None:endpoints['unavailable']+=1
    elif v==100:endpoints['ceiling']+=1
    elif v==0:endpoints['floor']+=1
for p in plan['pairs']:
    a,b=p['left_story_id'],p['right_story_id']; la,lb=mapping[a],mapping[b]
    if la[0]!=lb[0] or {la.split('-')[1],lb.split('-')[1]}!={'functional','static'}:raise ValueError('Pair labels differ')
    f=a if la.endswith('functional') else b;s=b if f==a else a
    fs,ss=value(scores[f]['canonical']),value(scores[s]['canonical'])
    eco='unavailable' if fs is None or ss is None else 'functional' if fs>ss else 'static' if fs<ss else 'tie'
    evals[eco]+=1
    cf,cs=controls[f],controls[s]
    fr=Fraction(cf['repeated'],cf['windows']);sr=Fraction(cs['repeated'],cs['windows'])
    lex='functional' if fr<sr else 'static' if fr>sr else 'tie';lexical[lex]+=1
    results=[]
    for order in ('ab','ba'):
        choice=outputs[(p['pair'],order)]; shown=(a,b) if order=='ab' else (b,a)
        if choice in ('TIE','CANNOT_ASSESS'):item=choice.lower()
        elif choice in ('A','B'):item='functional' if shown[0 if choice=='A' else 1]==f else 'static'
        else:raise ValueError('Invalid choice')
        results.append(item);summary[item]+=1
    paired_result=results[0] if results[0]==results[1] else 'order_disagreement'
    cross[paired_result]+=1
    if fr>sr:counterexample.append({'economy':eco,'paired_two_order':paired_result,'lower_repetition':lex})
if len(plan['pairs'])!=4 or len(counterexample)!=1 or lexical['functional']!=3:raise ValueError('Design geometry differs')
result={'policy':'refrain_confound_synthetic_development_v1','pairs':4,'stories':8,'pair_orders':8,
        'paired_order_choices':dict(summary),'paired_two_order_outcomes':dict(cross),
        'economy_pair_outcomes':dict(evals),'economy_endpoints_0_100':dict(endpoints),
        'lower_repetition_pair_outcomes':dict(lexical),'counterexample':counterexample[0],
        'blind_agent_review':'Eight intended classifications matched; alternative artistic readings were noted.',
        'limitations':['Four constructed pairs and an agent review are not human-quality labels or independent confirmation.',
                       'Only one pair reverses the lexical cue; format and question content differ.',
                       'Repeated words can have valid literary function; intended role change is not overall artistic merit.'],
        'economy_predictions_sha256':args.economy_sha256,'paired_predictions_sha256':args.pairs_sha256,
        'control_sha256':'2289c6ac6d4abbc18e6c631779be4c67e65efedf2d12d522ae312bae3cb187fc'}
raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
with args.output.open('xb') as f:f.write(raw)
print(json.dumps({'sha256':sha(raw),'paired':dict(cross),'economy':dict(evals),'counterexample':counterexample[0]}))
