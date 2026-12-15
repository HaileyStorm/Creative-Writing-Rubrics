"""Test the PsychDepth effect-domain lead on previously opened Dryad DEV30."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import hashlib,json,os,random,runpy
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--visual-root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
V=args.visual_root.resolve(strict=True)
SOURCE=V/'recent-evidence-census-20261209/dryad_holistic_zero_v1.py'
PIN='e9368b830df35a35e569f3a555063ee6147c2373ae9108c09e1bc442d6235ff7'
def sha(x):return hashlib.sha256(x).hexdigest()
def main():
 if sha(SOURCE.read_bytes())!=PIN:raise ValueError('historical source changed')
 m=runpy.run_path(str(SOURCE));read=m['read'];repo=m['REPO'];os.environ['HBQRS_ROOT']=str(repo)
 rows=[x for x in json.loads(read(m['SOL']))['endpoint_sol_rows'] if x['partition']=='DEV']
 sched=json.loads(read(m['SCHEDULE']));refs={x['opaque_story_id']:x for x in json.loads(read(m['TARGET']))};pub=json.loads(read(m['PUBLIC']));read(m['BRIDGE'])
 if len(rows)!=30 or {r['pass_id'] for r in rows}!=set(sched['selected_dev_ids']) or len({x['original_opaque_story_id'] for x in rows})!=30:raise ValueError('cohort')
 bridge=runpy.run_path(str(m['BRIDGE']))['Bridge'](repo)
 from hbqrs import weights
 modules=bridge.core.load_modules(repo/'registry/all_modules.json');bundle=bridge.core.resolve_bundle(bridge.core.load_bundles(repo/'bundles/all_bundles.json'),'prose.short_story')
 modules,bundle,_=weights.materialize_weight_profile(modules,bundle,None)
 data=[]
 for row in rows:
  verdicts=[{'question_id':v['question_id'],'verdict':v['verdict'],'confidence':0.0,'evidence':[],'note':'Synthetic state-only replay.'} for v in row['canonical_verdicts']]
  if len(verdicts)!=178:raise ValueError('verdict count')
  score=bridge.core.score_bundle(modules,bundle,verdicts,artifact_id='metadata-replay')
  if score['final_score']['observed']!=row['score'] or score['coverage']!=row['coverage'] or score['status']!='SCORED':raise ValueError('score mismatch')
  domains=[x for x in score['domains'] if x['domain_id']=='effect']
  if len(domains)!=1 or domains[0]['score']['observed'] is None or domains[0]['nominal_points']<=0:raise ValueError('effect unavailable')
  t=refs[row['original_opaque_story_id']]
  if t['partition']!='DEV':raise ValueError('target partition')
  y={}
  for axis in ('well_written','enjoyed'):
   q=t['axis_means'][axis];y[axis]=Fraction(q['numerator'],q['denominator'])
  data.append({'overall':Fraction(str(row['score'])),'effect':Fraction(str(domains[0]['score']['observed']))/Fraction(str(domains[0]['nominal_points'])),'references':y})
 bridge.check()
 for p in m['PINS']:read(p)
 out={};rng=random.Random(20261215)
 for axis in ('well_written','enjoyed'):
  truth=[x['references'][axis] for x in data];base=[x['overall'] for x in data];effect=[x['effect'] for x in data]
  if abs(m['rho'](base,truth)-pub['associations'][axis]['rho'])>1e-12:raise ValueError('baseline association mismatch')
  pairs=[];counts={k:Counter() for k in ('overall','effect')};ref_ties=0
  for i in range(30):
   for j in range(i):
    v=truth[i]-truth[j]
    if v==0:ref_ties+=1
    credits=[]
    for k in ('overall','effect'):
     x=data[i][k]-data[j][k];lab='tie' if not x or not v else 'correct' if x*v>0 else 'wrong';counts[k][lab]+=1;credits.append(1 if lab=='tie' else 2 if lab=='correct' else 0)
    pairs.append((i,j,credits[1]-credits[0]))
  boot=[]
  for _ in range(10000):
   w=Counter(rng.randrange(30) for _ in range(30));num=den=0
   for i,j,d in pairs:
    n=w[i]*w[j];num+=n*d;den+=n
   if den:boot.append(num/(2*den))
  boot.sort()
  credits={k:(counts[k]['correct']+counts[k]['tie']/2)/435 for k in counts}
  model_ties={k:sum(data[i][k]==data[j][k] for i in range(30) for j in range(i)) for k in ('overall','effect')}
  out[axis]={'model_ties':model_ties,'rho':{'overall':m['rho'](base,truth),'effect':m['rho'](effect,truth)},'pair_credit':credits,'counts':{k:dict(v) for k,v in counts.items()},'reference_ties':ref_ties,'effect_minus_overall':credits['effect']-credits['overall'],'paired_story_bootstrap_95_percent':[boot[249],boot[9749]],'usable_draws':len(boot)}
 result={'policy':'dryad_effect_domain_check_v2','stories':30,'pairs':435,'score_distribution':{k:{'distinct':len(set(x[k] for x in data)),'exact_floor':sum(x[k]==0 for x in data),'exact_ceiling':sum(x[k]==(100 if k=='overall' else 1) for x in data),'near_floor':sum(x[k]<=(10 if k=='overall' else Fraction(1,10)) for x in data),'near_ceiling':sum(x[k]>=(90 if k=='overall' else Fraction(9,10)) for x in data)} for k in ('overall','effect')},'bootstrap':'10000 paired story resamples, seed 20261215; conditional on released reader means','axes':out,'limitations':['Post-hoc on a previously opened selected development cohort; effect chosen from a separate prior PsychDepth analysis.','Reader means share an unknown dependency structure and need not be independent across stories.','Effect is normalized domain points without overall penalties; synthetic state-only replay on pinned current source is not historical-provider authentication.','Story selection, reader/model presentation, rounding and source provenance remain limited; no promotion or general superiority follows.']}
 raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with (args.output).open('xb') as f:f.write(raw)
 print(json.dumps({'sha256':sha(raw),**result},sort_keys=True))
if __name__=='__main__':main()
