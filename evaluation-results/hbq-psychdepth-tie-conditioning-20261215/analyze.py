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
 result={}
 for dim in DIMS:
  rows=[];tie_pairs=Counter();all_grids={m:[] for m in ('cwr','pds','effect')}
  for cases in groups.values():
   pairs=list(combinations(cases,2));per={m:[] for m in all_grids}
   for (a,ar),(b,br) in pairs:
    v={m:a[m][dim]-b[m][dim] for m in per}
    for m in per:tie_pairs[m]+=int(v[m]==0)
    for reader in readers:
     y=ar[reader][dim]-br[reader][dim]
     rows.append((v,y))
     for m in per:per[m].append(Fraction(1,2) if not v[m] or not y else Fraction(int(v[m]*y>0)))
   for m in per:all_grids[m].append(sum(per[m],Fraction())/len(per[m]))
  for m,key in [('cwr','cwr'),('pds','adapted_pds')]:
   if str(sum(all_grids[m],Fraction())/len(groups))!=old['dimensions'][dim]['credit_exact'][key]:raise ValueError('Original equal-premise result differs')
  strict=[(v,y) for v,y in rows if y]
  decided=[(v,y) for v,y in strict if v['pds']]
  def metrics(data,m):
   vals=[Fraction(1,2) if not v[m] else Fraction(int(v[m]*y>0)) for v,y in data]
   return {'n':len(vals),'ties':sum(not v[m] for v,y in data),'correct':sum(bool(v[m]) and v[m]*y>0 for v,y in data),'wrong':sum(bool(v[m]) and v[m]*y<0 for v,y in data),'credit':float(sum(vals,Fraction())/len(vals)) if vals else None}
  result[dim]={'reader_tied_slots':len(rows)-len(strict),'strict_reader_slots':len(strict),'pds_untied_strict_reader_slots':len(decided),'model_tied_pairs':dict(tie_pairs),'strict_all':{m:metrics(strict,m) for m in all_grids},'strict_pds_untied_common':{m:metrics(decided,m) for m in all_grids}}
 out={'policy':'psychdepth_tie_conditioning_diagnostic_v1','stories':51,'planned_stories':61,'premises':10,'readers':5,'pairs':110,'planned_pairs':158,'reader_pair_slots_per_dimension':550,'dimensions':result,'scope':'Post-hoc pooled slot credits on same 51 stories; common subset is selected by PDS non-tie and strict reader direction.','limits':['Strict reader slots and PDS-decisive subsets are not representative random samples; per-dimension denominators differ.','Repeated readers and shared stories/premises make slots dependent; pooled weighting is not the original equal-premise weighting.','This is an exposed development dataset with exploratory dimensional comparisons, different prompt/construct/scale and unresolved source presentation and encoding.','No new ratings, model calls, prospective validation or evidence of causation.']}
 data=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
 with args.output.open('xb') as f:f.write(data)
 print(json.dumps({'sha256':hashlib.sha256(data).hexdigest(),'dimensions':result},sort_keys=True))
if __name__=='__main__':main()
