from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json,runpy,sys
visual=Path(sys.argv[1]).resolve();output=Path(sys.argv[2]);root=visual/'psychdepth-practical-20261208';inputs=visual/'psychdepth-input-extractor-20261203/inputs-v1'
helper=root/'domain_reader_association_v1.py'
if sha256(helper.read_bytes()).hexdigest()!='9ec6574f66aff10106b89eb0b340c55f79478d430c0ead581decfddf9c58b05c':raise ValueError('helper changed')
api=runpy.run_path(str(helper));read,load=api['read'],api['load']
projection=load(root/'reference_projection.py','ad6178fb9893f33927219c4b25352dd0a72f105d1aced4aa5f364a429240ffec')
scanner=load(visual/'psychdepth-cohort-v2-20261203/projector.py','e0937c90177f0325929fbb6523ff288272ba2739c6a2359460c99edacfb25318')
qraw=read(visual/'psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json','01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736')
inv=json.loads(read(root/'verified-predictions/manifest-known-through-061.json','8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'))
manifest=json.loads(read(inputs/'manifest.json','ca78a0ed227116f18be2eddd5a7d7722b1eeebff883e5c87e6d6be10f24cf7a2'))
reference=read(visual/'psychdepth-inputs-20261203/human_annotations.csv','7ff10ab2466e52ad9085d71cf30dde8db0b3335d6190eb517e2c45c044867c6c')
refs=projection.project(reference,qraw,scanner);readers=sorted({r['participant_id'] for r in refs});lookup={(r['study_id'],r['participant_id']):r for r in refs}
queue={r['ordinal']:r for r in json.loads(qraw)['entries']};fields={r['ordinal']:r['fields']['text'] for r in manifest['entries']}
entries=[r for r in inv['records'] if r['case']>=5]
if len(entries)!=51 or len(readers)!=5:raise ValueError('unexpected cohort')
groups=defaultdict(list);by_prompt=defaultdict(list);question_counts=defaultdict(lambda:defaultdict(lambda:defaultdict(int)))
for e in entries:
 n=e['case'];field=fields[n];raw=(inputs/field['relative_path']).read_bytes()
 if {'bytes':len(raw),'sha256':sha256(raw).hexdigest()}!=field['UTF8_file']:raise ValueError('source bytes changed')
 flagged=any(0x80<=ord(c)<=0x9f for c in raw.decode('utf-8'))
 raw=read(root/f'verified-predictions/case-{n:03d}.json',e['sha256']);proof=json.loads(raw)['cwr_local_replay']
 report=json.loads(read(root/f'case-{n:03d}/cwr-run/score.json',proof['score_sha256']))
 domains=[d for d in report['domains'] if d['domain_id']=='mechanics']
 if len(domains)!=1 or domains[0]['score']['observed'] is None or report['final_score']['observed'] is None:raise ValueError('missing score')
 d=domains[0];reader_values=[]
 for rid in readers:
  row=lookup[queue[n]['study_id'],rid];vals=[row[k] for k in projection.QUALITY]
  if any(type(x) is not int for x in vals):raise ValueError('incomplete reader composite')
  reader_values.append(Fraction(sum(vals),len(vals)))
 item={'flagged':flagged,'score':Fraction(str(report['final_score']['observed'])),'mechanics':Fraction(str(d['score']['observed']))/Fraction(str(d['nominal_points'])),'readers':reader_values}
 group='c1' if flagged else 'clean'
 groups[group].append(item);by_prompt[queue[n]['premise_id']].append(item)
 for question in d['questions']:
  question_counts[question['question_id']][group][question['verdict']]+=1
if len(groups['c1'])!=19 or len(groups['clean'])!=32:raise ValueError('unexpected C1 counts')
def mean(items):return round(float(sum(items,Fraction())/len(items)),6) if items else None
stats={}
for key,items in sorted(groups.items()):stats[key]={'stories':len(items),'mean_saved_score':mean([i['score'] for i in items]),'mean_mechanics_share':mean([i['mechanics'] for i in items]),'mean_reader_composite':mean([x for i in items for x in i['readers']])}
tally={'mechanics_c1_higher':0,'mechanics_clean_higher':0,'mechanics_tied':0,'pairs':0,'prompt_groups':0,'score_c1_higher':0,'score_clean_higher':0,'score_tied':0,'reader_c1_higher':0,'reader_clean_higher':0,'reader_tied':0}
def tally_direction(value,prefix):tally[prefix+('_c1_higher' if value>0 else '_clean_higher' if value<0 else '_tied')]+=1
for rows in by_prompt.values():
 pairs=[(a,b) if a['flagged'] else (b,a) for a,b in combinations(rows,2) if a['flagged']!=b['flagged']]
 if pairs:tally['prompt_groups']+=1
 for a,b in pairs:
  tally['pairs']+=1;tally_direction(a['score']-b['score'],'score');tally_direction(a['mechanics']-b['mechanics'],'mechanics')
  for x,y in zip(a['readers'],b['readers']):tally_direction(x-y,'reader')
assert sum(tally['score_'+x] for x in ('c1_higher','clean_higher','tied'))==tally['pairs']
assert sum(tally['reader_'+x] for x in ('c1_higher','clean_higher','tied'))==5*tally['pairs']
result={'policy':'psychdepth_c1_saved_association_v2','cohort':'51 previously completed stories and five existing readers','groups':stats,'within_prompt_cross_group':tally,'posthoc_mechanics_question_states':{qid:{group:dict(sorted(states.items())) for group,states in sorted(groups.items())} for qid,groups in sorted(question_counts.items())},'limitations':['Exploratory previously exposed development data; C1 and clean texts differ in content and may differ in other ways.','Direction counts share stories, prompts and readers; neither 5 times the pair count nor all pairs are independent.','Frozen text may not match reader presentation, and control-character presence does not establish encoding intent.','No alternate decoding or new model run; cannot estimate an encoding effect or justify candidate promotion.','Mechanics question and pair breakdowns were added after observing the original group means.']}
raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
with output.open('xb') as f:f.write(raw)
print(json.dumps({'sha256':sha256(raw).hexdigest(),**result},sort_keys=True))
