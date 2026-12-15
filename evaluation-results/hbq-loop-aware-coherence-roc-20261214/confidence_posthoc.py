"""Retrospective confidence-projection comparison on frozen ROC predictions."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
import argparse,hashlib,json,random
from pathlib import Path
R=Path(__file__).resolve().parent
PRED='474c8a2b401a72ee8f29ce0e91a4a8fd39b8ebba0fbf9371bad2e994579dedde'
REF='50cc0db6e76abdfe011af54665536859342d4453f3c9e0c507b5eff8c6bebb92'
PLAN='2cfa5b8e60fe384da2e25810e1caafcd7b8174e2d881f401929ae695543f7c39'
PRIMARY='0a03081ff8c53ffb90598812a93eb13e4145451a5ae229663a5d19e239c9c77b'
def load(name,pin):
 raw=(R/name).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Input changed: '+name)
 return json.loads(raw)
def sign(x):return (x>0)-(x<0)
def bootstrap(values):
 rng=random.Random(20261214);n=len(values)
 samples=sorted(float(sum((values[rng.randrange(n)] for _ in range(n)),Fraction())/n) for _ in range(10000))
 return [samples[249],samples[9749]]
def stats(rows):
 groups=defaultdict(list)
 for row in rows:groups[row['context']].append(row)
 counts=Counter();credits=defaultdict(list);deltas={'canonical':[],'direct':[],'loop':[]};changed=Counter()
 for cases in groups.values():
  local=defaultdict(list)
  for a,b in combinations(cases,2):
   reference=sign(a['target']-b['target'])
   if not reference:counts['reference_ties']+=1;continue
   counts['strict_pairs']+=1
   for method in ('canonical','projection','direct','loop'):
    order=sign(a[method]-b[method]);key='correct' if order==reference else 'ties' if order==0 else 'wrong'
    counts[method+'_'+key]+=1;local[method].append(Fraction(1) if key=='correct' else Fraction(1,2) if key=='ties' else Fraction())
   original=sign(a['canonical']-b['canonical']);projection=sign(a['projection']-b['projection'])
   changed['strict_reversal']+=int(original*projection==-1);changed['canonical_tie_resolved']+=int(original==0 and projection!=0);changed['projection_tie_created']+=int(original!=0 and projection==0)
  if not local['projection']:continue
  group_means={m:sum(v,Fraction())/len(v) for m,v in local.items()}
  for m,x in group_means.items():credits[m].append(x)
  for other in deltas:deltas[other].append(group_means['projection']-group_means[other])
 result={'cases':len(rows),'contexts':len(groups),'counts':dict(counts),'order_changes':dict(changed),
         'equal_context_credit':{k:float(sum(v,Fraction())/len(v)) for k,v in credits.items()},'differences':{}}
 for other,v in deltas.items():
  result['differences']['projection_minus_'+other]={'difference':float(sum(v,Fraction())/len(v)),'paired_context_bootstrap_95_percent':bootstrap(v)}
 for field,lo,hi in (('canonical',0,100),('projection',0,1),('direct',1,5),('loop',1,5),('target',1,5)):
  vals=[x[field] for x in rows];width=Fraction(hi-lo);floor=Fraction(lo);ceiling=Fraction(hi)
  result.setdefault('distribution',{})[field]={'n':len(vals),'distinct':len(set(vals)),'exact_floor':sum(x==floor for x in vals),'exact_ceiling':sum(x==ceiling for x in vals),'near_floor':sum(x<=floor+width/10 for x in vals),'near_ceiling':sum(x>=ceiling-width/10 for x in vals)}
 return result
def main():
 global R
 p=argparse.ArgumentParser();p.add_argument('--study-root',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();R=a.study_root.resolve()
 pred=load('predictions-v1.private.json',PRED);ref=load('references-v1.private.json',REF);plan=load('prepared-private-v1/plan.json',PLAN);primary=load('aggregate-v1.json',PRIMARY)
 if (pred['plan_sha256'],pred['reference_values_opened'],pred['replayed_native_receipts'],ref['prediction_sha256'])!=(PLAN,False,288,PRED):raise ValueError('Freeze binding differs')
 rows=[]
 for x,y,z in zip(pred['rows'],ref['cases'],plan['cases'],strict=True):
  for key in ('ordinal','population','stratum','context_ordinal','case_id','condition_sha256','story_sha256'):
   if x[key]!=y[key] or y[key]!=z[key]:raise ValueError('Case binding differs')
  if y['state']!='accepted' or x['cwr']['canonical'] is None or x['cwr']['confidence_projection'] is None or x['baseline']['score'] is None or x['candidate']['score'] is None:continue
  rows.append({'pop':x['population'],'stratum':x['stratum'],'context':x['context_ordinal'],'target':Fraction(y['target']),
   'canonical':Fraction(str(x['cwr']['canonical'])),'projection':Fraction(x['cwr']['confidence_projection']),
   'direct':Fraction(str(x['baseline']['score'])),'loop':Fraction(str(x['candidate']['score']))})
 result={}
 for pop in ('crowdsource','inhouse'):
  cases=[r for r in rows if r['pop']==pop];q=stats(cases);prior=primary['populations'][pop]
  if q['cases']!=48 or q['counts']['strict_pairs']!=prior['direct_comparison']['counts']['strict_pairs'] or q['counts']['reference_ties']!=prior['direct_comparison']['counts']['reference_ties']:raise ValueError('Primary matched scope differs')
  for mine,old in (('canonical','canonical'),('direct','baseline'),('loop','candidate')):
   if abs(q['equal_context_credit'][mine]-prior['canonical_subset_comparison']['equal_context_credit'][old])>1e-12:raise ValueError('Previously reported credit differs')
  q['strata']={tag:stats([r for r in cases if r['stratum']==tag]) for tag in ('high_repetition','remaining_hash')}
  result[pop]=q
 out={'policy':'nextchapter_roc_confidence_posthoc_v2','prediction_sha256':PRED,'reference_sha256':REF,'primary_aggregate_sha256':PRIMARY,
      'selection':'Post-hoc analysis after references opened; projection values frozen before reference projection.',
      'limitations':'Same-source selected development panel; eight contexts per population, shared readers and stories, unverified source aggregation and presentation, possible prior exposure. This is not independent confirmation, proof of calibration, or a promotion decision.',
      'bootstrap':'10000 paired context resamples, seed 20261214; descriptive','populations':result}
 raw=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
 with a.output.open('xb') as f:f.write(raw)
 print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'populations':result},sort_keys=True))
if __name__=='__main__':main()
