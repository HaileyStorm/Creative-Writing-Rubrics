"""Compare a frozen pairwise development run with saved same-case references."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import random

PLAN_SHA='62aeace970c5034b235e9f9ec8ad42d3282be233b3c784822646382580155925'
OLD_SHA='f4c5026fb0bbafe1aaf42c2bf439290fca371772778acf41c887357b0b13b542'
REF_SHA='86add619397fcd45b490afa0e46305d3ba0335bfdb746f4e1cf0afc271c5c709'
def load(path,pin):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=pin: raise ValueError('Input hash differs: '+path.name)
    return json.loads(raw)
def sign(x): return (x>0)-(x<0)
def score(x): return Fraction(str(x)) if x is not None else None

p=argparse.ArgumentParser(); p.add_argument('--study-root',type=Path,required=True); p.add_argument('--prior-root',type=Path,required=True); p.add_argument('--freeze-sha256',required=True); p.add_argument('--output',type=Path,required=True); args=p.parse_args(); ROOT=args.study_root; SOURCE=args.prior_root
plan=load(ROOT/'prepared-v1/plan.json',PLAN_SHA)
pred=load(ROOT/'predictions-v1.private.json',args.freeze_sha256)
old=load(SOURCE/'combined-predictions-v1.private.json',OLD_SHA)
ref=load(SOURCE/'reference-q4-v1.private.json',REF_SHA)
if pred['policy']!='ludic_pairwise_predictions_v1' or pred['plan_sha256']!=PLAN_SHA or pred['planned']!=34:
    raise ValueError('Prediction contract differs')
decisions={(x['pair'],x['order']):x for x in pred['cases']}
if len(decisions)!=34: raise ValueError('Prediction identity differs')
by_case={x['case']:x for x in old['rows']}; metrics={x['item_id']:x for x in old['source_lpi']}; refs={x['item_id']:x for x in ref['rows']}
methods=('pairwise','direct','cwr','candidate','author_lpi','words')
counts={m:{'agree':0,'tie':0,'oppose':0} for m in methods}
same={m:{'agree':0,'tie':0,'oppose':0} for m in methods}
missing={'model':0,'reference':0,'reference_tie':0}; reversals=0; comparisons=[]
for i in range(17):
    first,second=plan['requests'][2*i:2*i+2]
    if first['pair']!=i+1 or second['pair']!=i+1 or (first['first_case'],first['second_case'])!=(second['first_case'],second['second_case']):
        raise ValueError('Pair identity differs')
    a,b=by_case[first['first_case']],by_case[first['second_case']]
    ra,rb=refs.get(a['item_id']),refs.get(b['item_id'])
    da,db=decisions[(i+1,'AB')],decisions[(i+1,'BA')]
    if any(x['state']!='completed' or x['decision']=='cannot_assess' for x in (da,db)):
        missing['model']+=1; continue
    if not ra or not rb or ra['reference_state']!='eligible' or rb['reference_state']!='eligible':
        missing['reference']+=1; continue
    target=sign(score(ra['overall_mean_fraction'])-score(rb['overall_mean_fraction']))
    if not target: missing['reference_tie']+=1; continue
    def normalized(row,order):
        x=row['decision']
        return 0 if x=='tie' else (1 if x==('A' if order=='AB' else 'B') else -1)
    left,right=normalized(da,'AB'),normalized(db,'BA')
    if left*right==-1: reversals+=1
    pair_direction=left if left==right else 0
    ma,mb=metrics[a['item_id']],metrics[b['item_id']]
    dirs={'pairwise':pair_direction}
    for method in ('direct','cwr','candidate'):
        dirs[method]=sign(score(a[method]['score'])-score(b[method]['score']))
    dirs['author_lpi']=sign(score(ma['author_lpi'])-score(mb['author_lpi']))
    dirs['words']=sign(a['words']-b['words'])
    row_credit={}
    for method in methods:
        relation=dirs[method]*target
        key='agree' if relation>0 else 'oppose' if relation<0 else 'tie'
        counts[method][key]+=1
        if ma['generator']==mb['generator']: same[method][key]+=1
        row_credit[method]=1.0 if relation>0 else 0.0 if relation<0 else .5
    comparisons.append(row_credit)
n=len(comparisons)
def credit(c):
    total=sum(c.values())
    return Fraction(2*c['agree']+c['tie'],2*total) if total else None
points={m:credit(counts[m]) for m in methods}
bootstrap={}; rng=random.Random(20261216)
if n:
    draws={m:[] for m in methods if m!='pairwise'}
    for _ in range(2000):
        sample=[comparisons[rng.randrange(n)] for _ in range(n)]
        for m in draws: draws[m].append(sum(r['pairwise']-r[m] for r in sample)/n)
    for m,values in draws.items():
        values.sort(); bootstrap[m]=[values[49],values[1949]]
complete=pred['completed']==34
passed=(points['pairwise']>=points['direct']+Fraction(1,20) and points['pairwise']>=points['author_lpi']-Fraction(3,100)
        and points['pairwise']>points['words']) if complete and n>=10 else None
result={'policy':'ludic_pairwise_development_aggregate_v1','plan_sha256':PLAN_SHA,'prediction_sha256':args.freeze_sha256,
        'prior_predictions_sha256':OLD_SHA,'prior_reference_sha256':REF_SHA,'planned_pairs':17,'native_receipts_replayed':pred['native_receipts_replayed'],
        'strict_common_pairs':n,'exclusions':missing,'strict_order_reversals_on_common':reversals,'partitions':counts,
        'pair_credit':{k:float(v) if v is not None else None for k,v in points.items()},
        'same_generator_partitions':same,'pairwise_minus_comparator_pair_bootstrap_95':bootstrap,
        'complete':complete,'exploratory_screen_met':passed,
        'limitations':['same-source development with previously opened expert references',
          'small disjoint pairs, repeated experts and possible training exposure',
          'pair bootstrap conditions on fixed stories and expert means; experts are not resampled',
          'expert ratings are not elicited pairwise votes']}
raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
with args.output.open('xb') as f: f.write(raw)
print(json.dumps({'aggregate_sha256':sha256(raw).hexdigest(),'strict_pairs':n,'screen':passed}))
