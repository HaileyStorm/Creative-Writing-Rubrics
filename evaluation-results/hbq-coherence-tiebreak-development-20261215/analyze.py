"""Development-only direct-first tie-break evaluation using retained seven-leaf banks."""
from pathlib import Path
from fractions import Fraction
from collections import Counter,defaultdict
from itertools import combinations
import argparse,hashlib,json,os
R=Path(__file__).resolve().parent;V=None
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p,h):
 raw=p.read_bytes()
 if sha(raw)!=h:raise ValueError('source mismatch '+p.name)
 return json.loads(raw)
def frac(x):return Fraction(str(x))
def sign(x):return (x>0)-(x<0)
def local_and_full(score,expected):
 if score['status']!='SCORED' or score['hard_gate_status']!='VALID' or len(score['domains'])!=1:raise ValueError('score ineligible')
 qs=score['domains'][0]['questions'];ids=[x['question_id'] for x in qs]
 if len(qs)!=7 or len(set(ids))!=7:raise ValueError('question inventory differs')
 n=d=Fraction();local=None;found=0
 for q in qs:
  is_local=q['question_id'].endswith('.local_sequence');found+=is_local
  state=q['verdict']
  if state not in ('YES','NO'):
   if state not in ('CANNOT_ASSESS','NOT_APPLICABLE'):raise ValueError('invalid verdict')
   continue
  c=frac(q['confidence']);w=frac(q['weight'])
  if not 0<=c<=1 or w<=0:raise ValueError('invalid confidence')
  value=c if state=='YES' else 1-c;n+=w*value;d+=w
  if is_local:local=value
 if found!=1 or not d:raise ValueError('criterion missing')
 full=n/d
 if full!=Fraction(expected):raise ValueError('full projection mismatch')
 return local,full
def predictions(a,b):
 d=sign(a['direct']-b['direct'])
 def tie_break(name):
  if d:return d
  x,y=a[name],b[name]
  return sign(x-y) if x is not None and y is not None else 0
 return {'direct':d,'direct_then_local':tie_break('local'),'direct_then_full':tie_break('full'),'direct_then_longer':tie_break('words'),'direct_then_shorter':d if d else -sign(a['words']-b['words']),'longer':sign(a['words']-b['words']),'shorter':-sign(a['words']-b['words'])}
def score_group(rows):
 out={m:Counter() for m in ('direct','direct_then_local','direct_then_full','direct_then_longer','direct_then_shorter','longer','shorter')};ties=0
 for a,b in combinations(rows,2):
  h=sign(a['human']-b['human'])
  if not h:ties+=1;continue
  for method,p in predictions(a,b).items():out[method]['tie' if not p else 'correct' if p==h else 'opposite']+=1
 def finish(c):
  n=c['correct']+c['tie']+c['opposite']
  return {'correct':c['correct'],'tie':c['tie'],'opposite':c['opposite'],'strict_pairs':n,'credit':float(Fraction(2*c['correct']+c['tie'],2*n)) if n else None}
 return {'reference_ties':ties,'methods':{m:finish(c) for m,c in out.items()}}
def cohort(kind):
 if kind=='cohesentia':
  root=V/'cohesentia-reserve-20261215';ph='4ebd9c4b3eed0b2a8e71425caf0e00614314c68d1ea70a39edf62048e8ae47e6';rh='81b55120a400ad64035c8c8507bf92780b6366a4c36d693243aa2d9343239652';score_dir='live-cohesentia-v1'
 else:
  root=V/'plotguided-confirmation-20261215';ph='9ef1bf259c831ca399a4ac474e32d58fa6b1192898f635ee120a85bfc106e173';rh='ef01d35f253c852268e8360b15c2606a77f45cef095c841ebfcdff0666598591';score_dir='live-plotguided-v1'
 p=read(root/'predictions-v1.private.json',ph);h=read(root/'references-v1.private.json',rh)
 if h.get('prediction_sha256')!=ph:raise ValueError('reference binding mismatch')
 out=[]
 for i,(a,b) in enumerate(zip(p['rows'],h['rows'],strict=True),1):
  if a['ordinal']!=i or b['ordinal']!=i or a['sourceKey']!=b['sourceKey']:raise ValueError('identity mismatch')
  if kind=='cohesentia':
   if a['storyID']!=b['storyID'] or b['holistic']['state']!='accepted':raise ValueError('reference invalid')
   human=frac(b['holistic']['consensus'])
  else:
   if b['human_rating_count']!=5 or b['distinct_rater_count']!=5:raise ValueError('reference invalid')
   human=frac(b['human_mean'])
  score=read(root/f'{score_dir}/case-{i:03d}/cwr/score.json',a['cwr']['score_sha256'])
  local,full=local_and_full(score,a['cwr']['confidence_projection'])
  out.append({'direct':frac(a['direct']),'local':local,'full':full,'human':human,'words':frac(a['words'])})
 if len(out)!=(49 if kind=='cohesentia' else 40):raise ValueError('case count')
 return out
def followup():
 root=V/'cohesentia-direct-tiebreak-20261215';ph='68f97e64e4d0885867ef27f8208e3955067a3dcef6f2ce5fd841dd7e039eea3c';rh='3fa14cf5ae07e7d1ea068373a3dd6b739cddff7a638aeea68b7132fb96d417ae';plan='24bee391a135469e02d480e3bf352ca9183fb5fe59e7d8798501c23e779d35b9'
 p=read(root/'predictions-v1.private.json',ph);h=read(root/'references-v1.private.json',rh)
 if h['prediction_sha256']!=ph or p['plan_sha256']!=plan or h['plan_sha256']!=plan or p['native_receipts_replayed']!=64:raise ValueError('followup binding')
 out=[]
 for i,(a,b) in enumerate(zip(p['cases'],h['cases'],strict=True),1):
  if a['ordinal']!=i or any(a[k]!=b[k] for k in ('ordinal','sourceKey','storyID')) or b['holistic']['state']!='accepted':raise ValueError('followup identity')
  score=read(root/f'live-v1/case-{i:03d}/cwr/score.json',a['cwr']['score_sha256']);local,full=local_and_full(score,a['cwr']['confidence_projection'])
  out.append({'direct':frac(a['direct']),'local':local,'full':full,'human':frac(b['holistic']['consensus']),'words':frac(a['words'])})
 if len(out)!=32:raise ValueError('followup count')
 return out
def nextchapter():
 root=V/'nextchapter-coherence-20261214';ph='a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da';rh='779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67'
 p=read(root/'predictions-v1.private.json',ph);h=read(root/'references-released_scalar_coherence_v1.private.json',rh)
 if h['prediction_freeze_sha256']!=ph:raise ValueError('reference binding')
 groups=defaultdict(list)
 for i,(a,b) in enumerate(zip(p['cases'],h['cases'],strict=True),1):
  if a['ordinal']!=i or any(a[k]!=b[k] for k in ('ordinal','population','context_ordinal','case_id','condition_sha256','story_sha256')) or b['state']!='accepted':raise ValueError('identity mismatch')
  if a['canonical'] is None or a['confidence_projection'] is None or a['direct'] is None:continue
  score=read(root/f'live-nextchapter-coherence-v1/case-{i:03d}/cwr/score.json',a['score_sha256']);local,full=local_and_full(score,a['confidence_projection'])
  groups[(a['population'],a['context_ordinal'])].append({'direct':frac(a['direct']),'local':local,'full':full,'human':frac(b['target']),'words':frac(a['words'])})
 result={}
 for pop in ('crowdsource','inhouse'):
  gs=[score_group(rows) for (population,_),rows in sorted(groups.items()) if population==pop]
  if len(gs)!=12:raise ValueError('context count')
  methods={}
  for name in ('direct','direct_then_local','direct_then_full','direct_then_longer','direct_then_shorter','longer','shorter'):
   vals=[g['methods'][name]['credit'] for g in gs if g['methods'][name]['strict_pairs']]
   total=Counter()
   for g in gs:
    for key in ('correct','tie','opposite','strict_pairs'):total[key]+=g['methods'][name][key]
   methods[name]={'equal_context_credit':sum(vals)/len(vals) if vals else None,'eligible_contexts':len(vals),'pooled_counts':dict(total)}
  result[pop]={'contexts':len(gs),'cases':sum(len(rows) for (population,_),rows in groups.items() if population==pop),'reference_ties':sum(g['reference_ties'] for g in gs),'methods':methods}
 return result
def main():
 global V
 ap=argparse.ArgumentParser();ap.add_argument('--visual-root',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);args=ap.parse_args();V=args.visual_root.resolve(strict=True)
 result={'policy':'coherence_direct_local_tiebreak_development_v2','cohesentia':score_group(cohort('cohesentia')),'cohesentia_followup':score_group(followup()),'plotguided':score_group(cohort('plotguided')),'nextchapter':nextchapter(),'rule':'Use direct-judgment ordering when strict; when direct ties, use the local-sequence or full confidence projection, retaining a tie if unavailable or equal.','limits':['Exploratory rules selected after references and previous criterion comparisons were observed; not preregistered, prospective, calibrated, or a promotion basis.','The local criterion comes from the original seven-question prompt, not a standalone evaluation.','Shared stories and readers make pair observations dependent; Next Chapter averages contexts equally.','Confidence is self-reported and is not an established probability; methods do not identify causes.']}
 if result['cohesentia']['methods']['direct']['strict_pairs']!=815 or result['cohesentia']['methods']['direct']['correct']!=740:raise ValueError('CoheSentia baseline differs')
 if result['cohesentia_followup']['methods']['direct']['strict_pairs']!=401 or abs(result['cohesentia_followup']['methods']['direct_then_full']['credit']-0.8528678304239401)>1e-12:raise ValueError('Followup baseline differs')
 if result['plotguided']['methods']['direct']['strict_pairs']!=718 or result['plotguided']['methods']['direct']['correct']!=439:raise ValueError('Plot-guided baseline differs')
 if result['nextchapter']['crowdsource']['cases']!=47 or result['nextchapter']['inhouse']['cases']!=48:raise ValueError('Next Chapter baseline differs')
 b=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with args.output.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 print(json.dumps({'sha256':sha(b),'cohesentia':result['cohesentia'],'cohesentia_followup':result['cohesentia_followup'],'plotguided':result['plotguided'],'nextchapter':result['nextchapter']}))
if __name__=='__main__':main()
