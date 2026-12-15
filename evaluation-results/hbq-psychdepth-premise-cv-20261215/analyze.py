"""Post-hoc within-premise CWR domain versus reader-dimension alignment."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import argparse,csv,hashlib,io,json,random
R=Path(__file__).resolve().parent
DIMS=('authenticity','empathy','engagement','emotion_provoking','narrative_complexity')
DOMAINS=('task','character','movement','language','setting','effect','fresh','mechanics','holistic')
METHODS=('cwr','pds')+DOMAINS
def read(p,h):
 b=p.read_bytes()
 if hashlib.sha256(b).hexdigest()!=h:raise ValueError('source mismatch: '+p.name)
 return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--visual-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 V=args.visual_root.resolve(strict=True);P=V/'psychdepth-practical-20261208';D=V/'psychdepth-author-pds-20261214'
 queue=json.loads(read(V/'psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json','01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736'))['entries']
 inv=json.loads(read(P/'verified-predictions/manifest-known-through-061.json','8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'))['records']
 old=json.loads(read(D/'dimensions-v1.json','992866494519d1935a25f5b7c4c0bdf7f682339336d485dee2ed00ea016c919f'))
 meta={x['ordinal']:x for x in queue};entries=[e for e in inv if e['case']>=5];groups=defaultdict(list);readers=None
 selected={str(meta[e['case']]['study_id']).encode('utf8') for e in entries}
 if len(entries)!=51 or len(selected)!=51:raise ValueError('cohort identities differ')
 human=defaultdict(dict)
 raw=read(V/'psychdepth-inputs-20261203/human_annotations.csv','7ff10ab2466e52ad9085d71cf30dde8db0b3335d6190eb517e2c45c044867c6c')
 lines=raw.splitlines();header=lines[0]
 if header.decode('utf-8-sig')!='participant_id,study_id,authenticity_score,empathy_score,engagement_score,emotion_provoking_score,narrative_complexity_score,human_likeness_score,story_id,premise_id,model_short,strategy':raise ValueError('reference header differs')
 for line in lines[1:]:
  if b'"' in line:raise ValueError('quoted records need a selective parser')
  fields=line.split(b',')
  if len(fields)!=12:raise ValueError('unexpected reference record shape')
  if fields[1] not in selected:continue
  row=next(csv.DictReader(io.StringIO(header.decode('utf-8-sig')+'\n'+line.decode('utf8')+'\n')))
  if row['participant_id'] in human[row['study_id']]:raise ValueError('duplicate reader')
  human[row['study_id']][row['participant_id']]=row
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
 # Leave one premise out; selection uses only the other nine premises.
 chosen={d:[] for d in DIMS};shared=[]
 def fold_average(d,m,indices):
  return sum((sum(grids[d][m][g],Fraction())/5 for g in indices),Fraction())/len(indices)
 for held in range(10):
  train=[g for g in range(10) if g!=held]
  for d in DIMS:
   chosen[d].append(sorted(DOMAINS,key=lambda m:(-fold_average(d,m,train),m))[0])
  shared.append(sorted(DOMAINS,key=lambda m:(-sum((fold_average(d,m,train) for d in DIMS),Fraction())/len(DIMS),m))[0])
 result={}
 for d in DIMS:
  metric=lambda m: sum((sum(grids[d][m][g],Fraction())/5 for g in range(10)),Fraction())/10
  def selected_mean(choices):return sum((sum(grids[d][choices[g]][g],Fraction())/5 for g in range(10)),Fraction())/10
  dim=selected_mean(chosen[d]);sh=selected_mean(shared)
  result[d]={'overall':float(metric('cwr')),'pds':float(metric('pds')),'posthoc_effect':float(metric('effect')),'heldout_selected_per_dimension':float(dim),'heldout_selected_shared':float(sh),'selected_domain_counts':dict(sorted(Counter(chosen[d]).items()))}
 output={'policy':'psychdepth_leave_one_premise_out_exploratory_v1','source_sha256':'05bd50851bb3ee0ed5ed213ddf214d63f1a88fc96d4615a0021518d253b46a3d','stories':51,'premises':10,'readers':5,'pairs':110,'dimensions':result,'shared_selected_domain_counts':dict(sorted(Counter(shared).items())),'method':'For each held-out premise, choose the domain with greatest equal-premise, equal-reader credit on the other nine; deterministic alphabetical tie break. Shared selector averages the five dimensions. Evaluate on the omitted premise with the same five readers.','limits':['Retrospective on already exposed development data, not prospective confirmation or a promotion criterion.','The same five readers appear in every fold; training folds overlap and pair slots are dependent.','Ten premise folds, 51 stories and five dimensions are too small to establish population performance.','PDS and CWR domains differ in construct, prompt, scale and coverage; domain selection reuses full-bank verdicts and omits total-score penalties.','Effect was previously selected on the full panel and is an optimistic reference, not a held-out comparator.']}
 data=(json.dumps(output,sort_keys=True,indent=2)+'\n').encode()
 path=args.output
 with path.open('xb') as f:f.write(data)
 print(json.dumps({'sha256':hashlib.sha256(data).hexdigest(),'result':result,'shared_selected_domain_counts':output['shared_selected_domain_counts']},sort_keys=True))
if __name__=='__main__':main()
