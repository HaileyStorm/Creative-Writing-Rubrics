"""Independent tuple-order recount for the exposed coherence tie-break analysis."""
from pathlib import Path
from fractions import Fraction
from itertools import combinations
from collections import Counter,defaultdict
import argparse,hashlib,json,runpy,os
R=Path(__file__).resolve().parent;V=None
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p,h):
 b=p.read_bytes()
 if sha(b)!=h:raise ValueError('source changed')
 return json.loads(b)
def main():
 global V
 ap=argparse.ArgumentParser();ap.add_argument('--visual-root',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);args=ap.parse_args();V=args.visual_root.resolve(strict=True)
 script=R/'analyze.py';raw=script.read_bytes()
 if sha(raw)!='1b1ee1f7a338e174dfda3d7efc446ea2959991d32b049fd12b8eccf4f969c03c':raise ValueError('source changed')
 m=runpy.run_path(str(script));m['cohort'].__globals__['V']=V;expected=read(R/'aggregate.json','6ce1e5dc28285182067bca8369efb2769f107464f4552106c8cc215ff5298265')
 def count(rows):
  c={k:Counter() for k in ('direct','direct_then_local','direct_then_full','direct_then_longer','direct_then_shorter','longer','shorter')}
  for a,b in combinations(rows,2):
   h=(a['human']>b['human'])-(a['human']<b['human'])
   if not h:continue
   def rank(name):
    if name=='direct':u,v=a['direct'],b['direct']
    elif name in ('longer','shorter'):
     u,v=a['words'],b['words']
     if name=='shorter':u,v=-u,-v
    else:
     aux={'direct_then_local':'local','direct_then_full':'full','direct_then_longer':'words','direct_then_shorter':'words'}[name]
     x,y=a[aux],b[aux]
     if x is None or y is None:x=y=Fraction(0)
     if name=='direct_then_shorter':x,y=-x,-y
     u,v=(a['direct'],x),(b['direct'],y)
    return (u>v)-(u<v)
   for name in c:
    q=rank(name);c[name]['tie' if q==0 else 'correct' if q==h else 'opposite']+=1
  return c
 def check(rows,expect):
  c=count(rows)
  for name,counts in c.items():
   result=expect['methods'][name]
   if any(counts[k]!=result[k] for k in ('correct','tie','opposite')):raise ValueError('pooled partition mismatch')
  return {k:dict(v) for k,v in c.items()}
 out={}
 for name,rows in [('cohesentia',m['cohort']('cohesentia')),('cohesentia_followup',m['followup']()),('plotguided',m['cohort']('plotguided'))]:out[name]=check(rows,expected[name])
 root=V/'nextchapter-coherence-20261214';ph='a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da';rh='779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67';p=read(root/'predictions-v1.private.json',ph);h=read(root/'references-released_scalar_coherence_v1.private.json',rh)
 if h['prediction_freeze_sha256']!=ph:raise ValueError('reference binding')
 groups=defaultdict(list)
 for i,(a,b) in enumerate(zip(p['cases'],h['cases'],strict=True),1):
  if a['ordinal']!=i or any(a[k]!=b[k] for k in ('ordinal','population','context_ordinal','case_id','condition_sha256','story_sha256')) or b['state']!='accepted':raise ValueError('case mismatch')
  if a['canonical'] is None or a['confidence_projection'] is None or a['direct'] is None:continue
  score=read(root/f'live-nextchapter-coherence-v1/case-{i:03d}/cwr/score.json',a['score_sha256']);local,full=m['local_and_full'](score,a['confidence_projection'])
  groups[(a['population'],a['context_ordinal'])].append({'direct':Fraction(str(a['direct'])),'local':local,'full':full,'human':Fraction(str(b['target'])),'words':Fraction(a['words'])})
 for pop in ('crowdsource','inhouse'):
  folds=[count(rows) for (population,_),rows in sorted(groups.items()) if population==pop]
  if len(folds)!=12:raise ValueError('context inventory')
  out[pop]={}
  for name in folds[0]:
   allc=Counter();credits=[]
   for fold in folds:
    c=fold[name];allc.update(c);n=sum(c.values())
    if n:credits.append(Fraction(2*c['correct']+c['tie'],2*n))
   exp=expected['nextchapter'][pop]['methods'][name]
   if any(allc[k]!=exp['pooled_counts'][k] for k in ('correct','tie','opposite')) or abs(float(sum(credits,Fraction())/len(credits))-exp['equal_context_credit'])>1e-12:raise ValueError('context recount mismatch')
   out[pop][name]={'correct':allc['correct'],'tie':allc['tie'],'opposite':allc['opposite']}
 result={'policy':'coherence_direct_tiebreak_independent_tuple_recount_v1','analysis_sha256':'1b1ee1f7a338e174dfda3d7efc446ea2959991d32b049fd12b8eccf4f969c03c','aggregate_sha256':'6ce1e5dc28285182067bca8369efb2769f107464f4552106c8cc215ff5298265','partitions':out,'limits':'Recounts tie-break direction and context aggregation using shared source loading and score-projection code; does not independently authenticate source receipts or reader values.'}
 b=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
 with args.output.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 print(json.dumps({'sha256':sha(b),'panels_recounted':5,'methods':7}))
if __name__=='__main__':main()
