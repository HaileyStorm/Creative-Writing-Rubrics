"""Analyze frozen matched predictions and human consensus using story-level paired bootstrap."""
import argparse,hashlib,json,math,random
from collections import Counter
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent
PLAN='8a2b350a10019b8dc227ca5aa5694b85bfc506b846cd1210ca75c8b5f896c5b5'
METHODS=('canonical','projection','direct','words')
def sha(x):return hashlib.sha256(x).hexdigest()
def load(p,h):
 b=p.read_bytes()
 if sha(b)!=h:raise ValueError('changed: '+p.name)
 return json.loads(b)
def sign(v):return (v>0)-(v<0)
def ranks(vals):
 order=sorted(range(len(vals)),key=vals.__getitem__);out=[0.0]*len(vals);i=0
 while i<len(order):
  j=i+1
  while j<len(order) and vals[order[j]]==vals[order[i]]:j+=1
  rank=(i+1+j)/2
  for k in order[i:j]:out[k]=rank
  i=j
 return out
def spearman(a,b):
 x,y=ranks(a),ranks(b);mx=sum(x)/len(x);my=sum(y)/len(y);dx=[v-mx for v in x];dy=[v-my for v in y];den=math.sqrt(sum(v*v for v in dx)*sum(v*v for v in dy))
 return sum(a*b for a,b in zip(dx,dy))/den if den else None
def endpoints(vals,lo=None,hi=None):
 d={'n':len(vals),'distinct':len(set(vals)),'min':float(min(vals)),'max':float(max(vals))}
 if lo is not None:
  width=hi-lo;d.update({'exact_floor':sum(v==lo for v in vals),'exact_ceiling':sum(v==hi for v in vals),'near_floor':sum(v<=lo+width/10 for v in vals),'near_ceiling':sum(v>=hi-width/10 for v in vals)})
 return d
def stats(rows,target,methods=METHODS,draws=10000):
 cases=[r for r in rows if r[target] is not None and all(r[m] is not None for m in methods)]
 if len(cases)<2: return {'matched_cases':len(cases),'state':'insufficient'}
 pairs=[];counts={m:Counter() for m in methods};ref_ties=0
 for i in range(len(cases)):
  for j in range(i+1,len(cases)):
   ref=sign(cases[i][target]-cases[j][target])
   if not ref:ref_ties+=1;continue
   vals=[]
   for m in methods:
    order=sign(cases[i][m]-cases[j][m]);k='tie' if not order else 'correct' if order==ref else 'wrong';counts[m][k]+=1;vals.append(1 if k=='tie' else 2 if k=='correct' else 0)
   pairs.append((i,j,vals[1]-vals[0],vals[1]-vals[2]))
 if not pairs:return {'matched_cases':len(cases),'reference_ties':ref_ties,'state':'no_strict_pairs'}
 score={m:(counts[m]['correct']+counts[m]['tie']/2)/len(pairs) for m in methods}
 rng=random.Random(20261215);boots=[[],[]];n=len(cases)
 for _ in range(draws):
  c=Counter(rng.randrange(n) for _ in range(n));den=s0=s1=0
  for i,j,d0,d1 in pairs:
   w=c[i]*c[j];den+=w;s0+=w*d0;s1+=w*d1
  if den:boots[0].append(s0/(2*den));boots[1].append(s1/(2*den))
 def interval(x):
  x.sort();n=len(x)
  return [x[int(.025*(n-1))],x[int(.975*(n-1))]] if n else None
 d={'matched_cases':len(cases),'all_pairs':n*(n-1)//2,'reference_ties':ref_ties,'strict_reference_pairs':len(pairs),'counts':{m:dict(counts[m]) for m in methods},'pair_credit':score,'differences':{},'spearman':{m:spearman([r[m] for r in cases],[r[target] for r in cases]) for m in methods},'distribution':{}}
 for k,other in enumerate(('canonical','direct')):d['differences']['projection_minus_'+other]={'difference':score['projection']-score[other],'story_bootstrap_95_percent':interval(boots[k]),'usable_draws':len(boots[k])}
 for m in methods:
  lim={'canonical':(0,100),'projection':(0,1),'direct':(0,5)}.get(m)
  d['distribution'][m]=endpoints([r[m] for r in cases],*(lim or (None,None)))
 d['distribution']['reference']=endpoints([r[target] for r in cases],0,5)
 return d
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--prediction-sha256',required=True);ap.add_argument('--reference-sha256',required=True);a=ap.parse_args()
 pred=load(R/'predictions-v1.private.json',a.prediction_sha256);ref=load(R/'references-v1.private.json',a.reference_sha256);plan=load(R/'prepared-v2/plan.json',PLAN)
 if pred['plan_sha256']!=PLAN or pred['reference_values_interpreted'] is not False or pred['replayed_native_receipts']!=80 or ref['prediction_sha256']!=a.prediction_sha256 or ref['plan_sha256']!=PLAN:raise ValueError('freeze mismatch')
 rows=[]
 for n,(p,q,z) in enumerate(zip(pred['rows'],ref['rows'],plan['cases'],strict=True),1):
  if p['ordinal']!=n or q['ordinal']!=n or z['ordinal']!=n or p['sourceKey']!=q['sourceKey'] or q['sourceKey']!=z['sourceKey']:raise ValueError('identity mismatch')
  c=p['cwr'];rows.append({'canonical':None if c['canonical'] is None else Fraction(str(c['canonical'])),'projection':None if c['confidence_projection'] is None else Fraction(c['confidence_projection']),'direct':p['direct'],'words':p['words'],'author':None if q['author_model'] is None else Fraction(str(q['author_model'])),'human':None if q['human_mean'] is None else Fraction(q['human_mean'])})
 if len(rows)!=40:raise ValueError('case count')
 primary=stats(rows,'human');author=stats(rows,'human',('canonical','projection','direct','words','author'))
 screen=None if primary.get('state') else (primary['matched_cases']>=25 and primary['strict_reference_pairs']>=100 and primary['pair_credit']['projection']-primary['pair_credit']['canonical']>=.05 and primary['pair_credit']['projection']-primary['pair_credit']['direct']>=-.03)
 out={'policy':'plotguided_plausibility_analysis_v1','plan_sha256':PLAN,'prediction_sha256':a.prediction_sha256,'reference_sha256':a.reference_sha256,'analysis_sha256':sha(Path(__file__).read_bytes()),'planned_cases':40,'planned_pairs':780,'primary':primary,'author_model_common_subset':author,'practical_transfer_screen_passed':screen,'limitations':['Selected separate source study; possible corpus, rater and model pretraining overlap.','Plausibility and seven-leaf coherence are distinct constructs, not general literary quality.','Five source ratings per story; story pairs and possibly raters are dependent.','Confidence projection is not a calibrated probability or an independent vote.']}
 b=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with (R/'aggregate-v1.json').open('xb') as f:f.write(b)
 print(json.dumps({'aggregate_sha256':sha(b),'screen':screen,'primary':primary,'author_model_common_subset':author},sort_keys=True))
if __name__=='__main__':main()
