"""Analyze fixed standalone outline predictions and selected references."""
from collections import Counter
from fractions import Fraction
import argparse,hashlib,json,math,os,random
from pathlib import Path
R=Path(__file__).resolve().parent
PLAN='5bd61cbd95e99416ec5de1bfc030e37d73efc8fb0807238143215d97c6ad1a08'
DESIGN='2e5f5c185c18350116ba3cb623716b46a65dd01c37cdb430ed8dad81ac10f9ec'
def load(p,pin):
 b=p.read_bytes()
 if hashlib.sha256(b).hexdigest()!=pin:raise ValueError('Input differs')
 return json.loads(b)
def score(s):
 if s['bundle_id']!='experimental.unspecified_outline_planning_v1':raise ValueError('Wrong bundle')
 if s['status']!='SCORED' or s['hard_gate_status']!='VALID' or s['coverage']<.9:return None
 domains=s['domains']
 if len(domains)!=4 or {d['domain_id'] for d in domains}!={'task','skeleton','causality','arcs'}:raise ValueError('Wrong domains')
 if any(not d['active'] or d['score']['observed'] is None for d in domains):return None
 value=s['final_score']['observed']
 if type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<=100:raise ValueError('Invalid score')
 return value
def direction(x,y):return None if x is None or y is None else (x>y)-(x<y)
def choice(x,rev):
 if x=='first_plot':return -1 if rev else 1
 if x=='second_plot':return 1 if rev else -1
 if x in ('both_good','both_bad'):return 0
 raise ValueError('Invalid direct choice')
def summarize(values):
 c=Counter(values);n=sum(c.values())
 return {'agree':c['agree'],'tie':c['tie'],'opposite':c['opposite'],'n':n,
         'credit':float(Fraction(2*c['agree']+c['tie'],2*n)) if n else None}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--predictions-sha256',required=True);ap.add_argument('--references-sha256',required=True);a=ap.parse_args()
 if hashlib.sha256((R/'DESIGN-v1.md').read_bytes()).hexdigest()!=DESIGN:raise ValueError('Design differs')
 plan=load(R/'prepared-v1/plan.private.json',PLAN);p=load(R/'predictions-continuation-v1.private.json',a.predictions_sha256);h=load(R/'references-continuation-v1.private.json',a.references_sha256)
 if p.get('policy')!='doc_outline_holdout_continuation_predictions_v1' or p.get('plan_sha256')!=PLAN or p.get('native_receipts_replayed')!=230 or p.get('human_response_values_decoded') is not False or h.get('policy')!='doc_outline_holdout_continuation_references_v1' or h.get('plan_sha256')!=PLAN or h.get('prediction_sha256')!=a.predictions_sha256:raise ValueError('Freeze differs')
 if len(plan['pairs'])!=24 or any(len(x)!=23 for x in (p['cases'],h['cases'])):raise ValueError('Scope differs')
 outcomes={name:[] for name in ('feature','direct','length')};common={name:[] for name in outcomes};secondary={name:[] for name in ('feature','length')};diffs=[];metadata=Counter();values=[]
 q1={'Plot A':1,'Plot B':-1,'Both are interesting; hard to say which is better':0,'Neither is interesting; hard to say which is better':0}
 q5={'Plot A':1,'Plot B':-1,'I liked elements in both equally':0,'I did not identify with or care for either':0}
 def add(bucket,name,d,ref):
  bucket[name].append('tie' if d==0 else 'agree' if d==ref else 'opposite')
 for planrow,pr,hr in zip(plan['pairs'][1:],p['cases'],h['cases'],strict=True):
  if len({(x['ordinal'],x['source_id']) for x in (planrow,pr,hr)})!=1:raise ValueError('Selection differs')
  x,y=pr['plots'];u,v=score(x['score']),score(y['score']);values.extend(z for z in (u,v) if z is not None)
  feature=direction(u,v);length=direction(x['words'],y['words']);metadata['eligible_pairs']+=feature is not None
  f,r=pr['direct']
  if (f['order'],r['order'])!=('forward','reverse'):raise ValueError('Order differs')
  fv,rv=choice(f['choice'],False),choice(r['choice'],True)
  distinct_ties={f['choice'],r['choice']}=={'both_good','both_bad'}
  direct=fv if fv==rv and not distinct_ties else None
  metadata['direct_order_discordant']+=direct is None
  ref=q1.get(hr['q1']);metadata['q1_strict']+=ref in (-1,1);metadata['q1_tie']+=ref==0;metadata['q1_missing']+=ref is None
  if ref in (-1,1):
   for name,value in [('feature',feature),('direct',direct),('length',length)]:
    if value is not None:add(outcomes,name,value,ref)
   if feature is not None and direct is not None:
    for name,value in [('feature',feature),('direct',direct),('length',length)]:add(common,name,value,ref)
    credit=lambda d:Fraction(1,2) if d==0 else Fraction(int(d==ref))
    diffs.append((credit(feature)-credit(direct),credit(feature)-credit(length)))
  ref5=q5.get(hr['q5'])
  if ref5 in (-1,1):
   for name,value in [('feature',feature),('length',length)]:
    if value is not None:add(secondary,name,value,ref5)
 n=len(diffs);delta_direct=sum((x[0] for x in diffs),Fraction())/n if n else None;delta_length=sum((x[1] for x in diffs),Fraction())/n if n else None
 feasible=metadata['eligible_pairs']>=18 and n>=8
 screen='insufficient' if not feasible else 'pass' if delta_direct>=Fraction(1,20) and delta_length>=Fraction(1,20) else 'fail'
 bootstrap=None
 if n:
  rng=random.Random(20261215);draws=sorted(float(sum((rng.choice(diffs)[0] for _ in range(n)),Fraction())/n) for _ in range(5000));bootstrap=[draws[124],draws[4874]]
 out={'policy':'doc_outline_holdout_continuation_analysis_v1','plan_sha256':PLAN,'design_sha256':DESIGN,'prediction_sha256':a.predictions_sha256,'reference_sha256':a.references_sha256,'planned_pairs':24,'completed_pairs':23,'missing_pair_ordinals':[1],'metadata':dict(metadata),'scale':{'eligible':len(values),'floor':sum(x==0 for x in values),'near_floor_le_10':sum(x<=10 for x in values),'ceiling':sum(x==100 for x in values),'near_ceiling_ge_90':sum(x>=90 for x in values)},'per_method':{k:summarize(v) for k,v in outcomes.items()},'common':{k:summarize(v) for k,v in common.items()},'secondary_q5':{k:summarize(v) for k,v in secondary.items()},'feature_minus_direct':float(delta_direct) if n else None,'feature_minus_length':float(delta_length) if n else None,'conditional_pair_bootstrap_95_feature_minus_direct':bootstrap,'screen':screen,'limits':'Single reader per pair and possibly shared reviewers; same source as exploratory pilot; one-attempt missingness preserved. Conditional pair bootstrap is not independent-reader inference. Narrow screen is not source-independent validation or a release decision.'}
 raw=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with (R/'analysis-continuation-v1.json').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'screen':screen,'eligible_pairs':metadata['eligible_pairs'],'common_strict_pairs':n}))
if __name__=='__main__':main()
