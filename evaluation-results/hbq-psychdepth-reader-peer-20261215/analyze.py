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
  for rr in readers:refs[rr]['composite']=sum((refs[rr][d] for d in DIMS),Fraction())/len(DIMS)
  vals['cwr']['composite']=Fraction(pred['cwr']);vals['pds']['composite']=Fraction(pred['pds'])
  groups[q['premise_id']].append((vals,refs))
 if len(groups)!=10 or sum(len(x)*(len(x)-1)//2 for x in groups.values())!=110:raise ValueError('pair geometry')
 old_composite=json.loads(read(D/'aggregate-v1.json','466ea6ae06c6b359adab1cbb84d07913c2bbb3d6e34af96b77e606995963a122'))['equal_premise_reader_credit_exact']
 result={}
 for dim in DIMS+('composite',):
  premise_values={m:[] for m in ('cwr','pds','other_readers_mean')};strict=[];all_ties=Counter()
  for cases in groups.values():
   pairs=list(combinations(cases,2));per={m:[] for m in premise_values}
   for (a,ar),(b,br) in pairs:
    for reader in readers:
     y=ar[reader][dim]-br[reader][dim]
     peer=sum((ar[rr][dim]-br[rr][dim] for rr in readers if rr!=reader),Fraction())/(len(readers)-1)
     v={'cwr':a['cwr'][dim]-b['cwr'][dim],'pds':a['pds'][dim]-b['pds'][dim],'other_readers_mean':peer}
     all_ties['reader']+=int(not y)
     for m in per:
      all_ties[m]+=int(not v[m])
      per[m].append(Fraction(1,2) if not y or not v[m] else Fraction(int(v[m]*y>0)))
     if y:strict.append((y,v))
   for m in per:premise_values[m].append(sum(per[m],Fraction())/len(per[m]))
  credit={m:sum(v,Fraction())/len(groups) for m,v in premise_values.items()}
  for m,key in [('cwr','cwr'),('pds','adapted_pds')]:
   expected=old_composite[key] if dim=='composite' else old['dimensions'][dim]['credit_exact'][key]
   if str(credit[m])!=expected:raise ValueError('Original equal-premise result differs for '+dim+' '+m)
  def strict_result(m):
   counts=Counter('tie' if not v[m] else 'agree' if v[m]*y>0 else 'opposite' for y,v in strict)
   return {'n':len(strict),'agree':counts['agree'],'tie':counts['tie'],'opposite':counts['opposite'],'credit':float(Fraction(2*counts['agree']+counts['tie'],2*len(strict)))}
  diffs={}
  for m in ('cwr','pds'):
   vals=[]
   for left in range(len(groups)):
    idx=[i for i in range(len(groups)) if i!=left]
    vals.append(sum((premise_values[m][i]-premise_values['other_readers_mean'][i] for i in idx),Fraction())/len(idx))
   diffs[m]=[float(min(vals)),float(max(vals))]
  result[dim]={'equal_premise_credit':{m:float(v) for m,v in credit.items()},'strict_reader_slots':len(strict),'all_reader_ties':all_ties['reader'],'strict_pooled':{m:strict_result(m) for m in premise_values},'leave_one_premise_out_model_minus_peer_range':diffs}
 out={'policy':'psychdepth_leave_one_reader_peer_reference_v1','stories':51,'planned_stories':61,'premises':10,'readers':5,'pairs':110,'planned_pairs':158,'reader_pair_slots_per_dimension':550,'dimensions':result,'peer_definition':'Mean of the four other readers for the same two stories and dimension; composite is the within-reader mean of five dimensions. The evaluated reader is excluded.','method':'Half credit for a model/peer or evaluated-reader tie. Main credit averages slots within each premise then weights the ten premises equally; secondary comparison pools only strict evaluated-reader slots.','limits':['Post-hoc development analysis, not a human ceiling, new human labels, independent confirmation or proof of population performance.','Readers and stories recur; peer means and held-reader scores are dependent.','Models and peers receive different information and answer in different ways; presentation and encoding differences remain.','Ten premises, five readers and missing cases limit inference; leave-one-premise-out ranges are sensitivity ranges, not confidence intervals.']}
 data=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
 with args.output.open('xb') as f:f.write(data)
 print(json.dumps({'sha256':hashlib.sha256(data).hexdigest(),'dimensions':result},sort_keys=True))
if __name__=='__main__':main()
