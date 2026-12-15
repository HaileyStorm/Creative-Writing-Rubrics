"""Post-hoc within-premise CWR domain versus reader-dimension alignment."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import csv,hashlib,io,json,random
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--visual-root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);ARGS=parser.parse_args()
V=ARGS.visual_root.resolve(strict=True);P=V/'psychdepth-practical-20261208';D=V/'psychdepth-author-pds-20261214'
DIMS=('authenticity','empathy','engagement','emotion_provoking','narrative_complexity')
DOMAINS=('task','character','movement','language','setting','effect','fresh','mechanics','holistic')
METHODS=('cwr','pds')+DOMAINS
def read(p,h):
 b=p.read_bytes()
 if hashlib.sha256(b).hexdigest()!=h:raise ValueError('source mismatch: '+p.name)
 return b
def main():
 queue=json.loads(read(V/'psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json','01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736'))['entries']
 inv=json.loads(read(P/'verified-predictions/manifest-known-through-061.json','8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'))['records']
 old=json.loads(read(D/'dimensions-v1.json','992866494519d1935a25f5b7c4c0bdf7f682339336d485dee2ed00ea016c919f'))
 human=defaultdict(dict)
 raw=read(V/'psychdepth-inputs-20261203/human_annotations.csv','7ff10ab2466e52ad9085d71cf30dde8db0b3335d6190eb517e2c45c044867c6c')
 for row in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')):
  if row['participant_id'] in human[row['study_id']]:raise ValueError('duplicate reader')
  human[row['study_id']][row['participant_id']]=row
 meta={x['ordinal']:x for x in queue};entries=[e for e in inv if e['case']>=5];groups=defaultdict(list);readers=None
 if len(entries)!=51:raise ValueError('cohort count')
 for e in entries:
  q=meta[e['case']];raw=read(P/f'verified-predictions/case-{e["case"]:03d}.json',e['sha256'])
  if len(raw)!=e['bytes']:raise ValueError('record size')
  pred=json.loads(raw);report=json.loads(read(P/f'case-{e["case"]:03d}/cwr-run/score.json',pred['cwr_local_replay']['score_sha256']))
  h=human[q['study_id']]
  if len(h)!=5 or any(x['story_id']!=q['story_id'] or x['premise_id']!=q['premise_id'] for x in h.values()):raise ValueError('reader identity')
  if readers is None:readers=sorted(h)
  if readers!=sorted(h):raise ValueError('reader panel')
  domains={}
  for x in report['domains']:
   k=x['domain_id'];score=x['score']['observed'];points=x['nominal_points']
   if k in domains or score is None or not points:raise ValueError('invalid domain')
   domains[k]=Fraction(str(score))/Fraction(str(points))
  if set(domains)!=set(DOMAINS):raise ValueError('domain inventory')
  vals={'cwr':{d:Fraction(pred['cwr']) for d in DIMS},'pds':{d:Fraction(pred['pds_components'][d]) for d in DIMS}}
  vals.update({k:{d:v for d in DIMS} for k,v in domains.items()})
  refs={r:{d:Fraction(int(h[r][d+'_score'])) for d in DIMS} for r in readers}
  if any(not 1<=refs[r][d]<=5 or not 1<=vals['pds'][d]<=5 for r in readers for d in DIMS):raise ValueError('score range')
  groups[q['premise_id']].append((vals,refs))
 if len(groups)!=10 or sum(len(x)*(len(x)-1)//2 for x in groups.values())!=110:raise ValueError('pair geometry')
 grids={d:{m:[] for m in METHODS} for d in DIMS};ties={d:Counter() for d in DIMS};hties=Counter()
 for cases in groups.values():
  pairs=list(combinations(cases,2))
  for d in DIMS:
   for m in METHODS:
    per=[]
    for reader in readers:
     total=Fraction()
     for (a,ar),(b,br) in pairs:
      x=a[m][d]-b[m][d];y=ar[reader][d]-br[reader][d]
      total+=Fraction(1,2) if not x or not y else int(x*y>0)
      if reader==readers[0]:ties[d][m]+=int(x==0)
      if m=='cwr':hties[d]+=int(y==0)
     per.append(total/len(pairs))
    grids[d][m].append(per)
 out={}
 for d in DIMS:
  credits={m:sum((sum(g,Fraction())/5 for g in grids[d][m]),Fraction())/10 for m in METHODS}
  expected=old['dimensions'][d]['credit_exact']
  if str(credits['cwr'])!=expected['cwr'] or str(credits['pds'])!=expected['adapted_pds']:raise ValueError('prior dimension comparison mismatch')
  out[d]={'credits_exact':{m:str(x) for m,x in credits.items()},'credits':{m:float(x) for m,x in credits.items()},'model_ties_among_110_pairs':dict(ties[d]),'human_ties_among_550_slots':hties[d]}
 # Focal, post-hoc diagnostic contrasts; shared crossed draws preserve paired structure.
 rng=random.Random(20261215)
 focal={d:{domain+'_minus_'+control:[] for domain in ('character','effect') for control in ('cwr','pds')} for d in DIMS}
 for _ in range(10000):
  gs=[rng.randrange(10) for _ in range(10)];rs=[rng.randrange(5) for _ in range(5)]
  for d in DIMS:
   for domain in ('character','effect'):
    for control in ('cwr','pds'):
     grid=grids[d];focal[d][domain+'_minus_'+control].append(sum(float(grid[domain][g][r]-grid[control][g][r]) for g in gs for r in rs)/50)
 for d in DIMS:
  out[d]['focal_paired_crossed_intervals']={}
  for key,vals in focal[d].items():
   vals.sort();out[d]['focal_paired_crossed_intervals'][key]=[vals[249],vals[9749]]
 result={'policy':'psychdepth_domain_dimension_diagnostic_v2' ,'stories':51,'premises':10,'readers':5,'pairs':110,'reader_pair_slots_per_dimension':550,'domains':DOMAINS,'dimensions':out,'bootstrap':'10000 paired crossed premise and reader resamples; seed 20261215; unadjusted and conditional','limitations':['Post-hoc 45 overlapping domain-by-dimension comparisons on an already exposed, nonrandom panel.','CWR domain scores normalize saved observed points by nominal points; applicability and question coverage vary. Domain scores do not include overall penalties and are not independent judgments.','Different constructs, prompts, batch sizes, model contexts, source display and encoding limit comparisons.','Repeated stories and readers mean pair slots are dependent. No causal, population, human-validation or promotion claim follows.']}
 raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
 with (ARGS.output).open('xb') as f:f.write(raw)
 print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'dimensions':out},sort_keys=True))
if __name__=='__main__':main()
