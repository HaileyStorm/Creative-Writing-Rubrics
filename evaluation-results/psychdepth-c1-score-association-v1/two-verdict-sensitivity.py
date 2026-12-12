from collections import defaultdict,Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json,runpy,sys
visual=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);root=visual/'psychdepth-practical-20261208';inputs=visual/'psychdepth-input-extractor-20261203/inputs-v1'
helper=root/'domain_reader_association_v1.py'
if sha256(helper.read_bytes()).hexdigest()!='9ec6574f66aff10106b89eb0b340c55f79478d430c0ead581decfddf9c58b05c':raise ValueError('helper changed')
api=runpy.run_path(str(helper));read,load=api['read'],api['load']
projection=load(root/'reference_projection.py','ad6178fb9893f33927219c4b25352dd0a72f105d1aced4aa5f364a429240ffec')
scanner=load(visual/'psychdepth-cohort-v2-20261203/projector.py','e0937c90177f0325929fbb6523ff288272ba2739c6a2359460c99edacfb25318')
qraw=read(visual/'psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json','01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736')
inv=json.loads(read(root/'verified-predictions/manifest-known-through-061.json','8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'))
manifest=json.loads(read(inputs/'manifest.json','ca78a0ed227116f18be2eddd5a7d7722b1eeebff883e5c87e6d6be10f24cf7a2'))
reference=read(visual/'psychdepth-inputs-20261203/human_annotations.csv','7ff10ab2466e52ad9085d71cf30dde8db0b3335d6190eb517e2c45c044867c6c')
refs=projection.project(reference,qraw,scanner);readers=sorted({r['participant_id'] for r in refs});lookup={(r['study_id'],r['participant_id']):r for r in refs};queue={r['ordinal']:r for r in json.loads(qraw)['entries']};fields={r['ordinal']:r['fields']['text'] for r in manifest['entries']}
groups=defaultdict(list);deltas=[];targets={'core.mechanics_and_presentation.cleanliness','core.mechanics_and_presentation.typography'}
for e in inv['records']:
 n=e['case']
 if n<5:continue
 f=fields[n];raw=(inputs/f['relative_path']).read_bytes()
 if {'bytes':len(raw),'sha256':sha256(raw).hexdigest()}!=f['UTF8_file']:raise ValueError('input changed')
 flag=any(128<=ord(c)<=159 for c in raw.decode('utf8'))
 proof=json.loads(read(root/f'verified-predictions/case-{n:03d}.json',e['sha256']))['cwr_local_replay'];report=json.loads(read(root/f'case-{n:03d}/cwr-run/score.json',proof['score_sha256']))
 if report['active_nominal_points']!=100 or report['status']!='SCORED' or any(d['score']['observed'] is None for d in report['domains']):raise ValueError('score assumptions failed')
 d=next(x for x in report['domains'] if x['domain_id']=='mechanics');q=[x for x in d['questions'] if x['question_id'] in targets]
 if len(q)!=2 or {x['question_id'] for x in q}!=targets or d['nominal_points']!=5:raise ValueError('unexpected mechanics')
 orig=Fraction(str(report['final_score']['observed']));base=Fraction(str(report['base_score']['observed']));pen=Fraction(str(report['penalty_deduction']['observed']))
 if abs(max(Fraction(),base-pen)-orig)>Fraction(1,10000) or orig<=0:raise ValueError('saved rounding or floor differs')
 delta=Fraction()
 if flag:
  if any(x['verdict']!='NO' for x in q):raise ValueError('unexpected target state')
  assessed=Fraction(str(d['weights']['passed']))+Fraction(str(d['weights']['failed']))
  delta=Fraction(str(d['nominal_points']))*sum((Fraction(str(x['weight'])) for x in q),Fraction())/assessed
  deltas.append(delta)
 vals=[]
 for rid in readers:
  row=lookup[queue[n]['study_id'],rid];a=[row[k] for k in projection.QUALITY]
  if any(type(x) is not int for x in a):raise ValueError('reader missing')
  vals.append(Fraction(sum(a),len(a)))
 groups[queue[n]['premise_id']].append({'flag':flag,'old':orig,'new':orig+delta,'readers':vals})
if len(deltas)!=19 or len(groups)!=10 or len(readers)!=5:raise ValueError('unexpected cohort')
def direction(x):return (x>0)-(x<0)
def credit(a,b):return Fraction(1,2) if not a or not b else Fraction(int(a==b))
points=[];changes=Counter();cross=Counter();near=0;pairs=0
for rows in groups.values():
 oldtotal=newtotal=Fraction();n=0
 for a,b in combinations(rows,2):
  pairs+=1;x=direction(a['old']-b['old']);y=direction(a['new']-b['new'])
  changes['unchanged' if x==y else 'strict_reversal' if x*y==-1 else 'tie_transition']+=1
  if a['flag']!=b['flag']:
   z=(a,b) if a['flag'] else (b,a);cross['pairs']+=1
   cross['hyp_affected_higher' if z[0]['new']>z[1]['new'] else 'hyp_clean_higher' if z[0]['new']<z[1]['new'] else 'hyp_tie']+=1
  if 0<abs(a['new']-b['new'])<=Fraction(2,10000):near+=1
  for u,v in zip(a['readers'],b['readers']):
   oldtotal+=credit(x,direction(u-v));newtotal+=credit(y,direction(u-v));n+=1
 if n:points.append((oldtotal/n,newtotal/n))
assert pairs==110 and len(points)==10
old=sum((x for x,_ in points),Fraction())/len(points);new=sum((y for _,y in points),Fraction())/len(points)
if old!=Fraction(1637,3000):raise ValueError('baseline does not reproduce prior equal-prompt result')
result={'policy':'psychdepth_c1_two_verdict_hypothesis_v1','cases':51,'hypothetically_changed_cases':19,'within_prompt_pairs':pairs,'equal_prompt_reader_credit':{'saved':round(float(old),6),'hypothetical':round(float(new),6),'difference':round(float(new-old),6)},'affected_score_increase':{'min':round(float(min(deltas)),6),'max':round(float(max(deltas)),6),'mean':round(float(sum(deltas,Fraction())/len(deltas)),6)},'pair_direction_changes':dict(changes),'cross_c1_pairs':dict(cross),'hypothetical_pair_gaps_within_0_0002':near,'limitations':['Uses rounded saved score and weight reports; close hypothetical comparisons can be rounding-sensitive.','Only a hypothetical NO-to-YES replacement for two criteria on C1 texts; no corrected text or model verdict was observed.','Post-result development sensitivity with dependent readers, stories and prompts; not causal evidence, human validation or promotion.']}
raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
with out.open('xb') as f:f.write(raw)
print(json.dumps({'sha256':sha256(raw).hexdigest(),**result},sort_keys=True))
