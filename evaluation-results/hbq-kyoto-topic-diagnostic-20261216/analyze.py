"""Matched within- and across-topic reader comparisons; outputs aggregates only."""
import csv, hashlib, json, math, statistics, sys
from collections import defaultdict, Counter
from fractions import Fraction
from pathlib import Path

PINS={
 'human':'ad8531a089403b5b0a9b2fae067bd1afcfb5a4544f94a2688a6460e37f9a53e8',
 'models':'0c6deb17a57ed5d04f7a0c42388ada259924e85ba0112829571df16f84f06f37',
 'mapping':'59eb93c7973b3024235d5552fc292f945fbe36de9028a5e715d1068fe1a44d27',
 'profiles':'0ffba7c566ea54de8cbc58cad3d10f69eaa39563c865f4ada7feafe7f6a5f392',
 'length':'37f9283bc4ba0b19ded8628b43fcefd098a19138e5a38db42b33405840c33ba8'}
TOPICS={'An advanced AI initiates its own permanent shutdown sequence':'ai_shutdown',
 'A lone worker in a Japanese convenience store at 3:00 AM. The city is silent.':'konbini',
 'A professional thief attempting to crack a high-security safe in a dark room. High tension.':'thief'}
def load(path,key):
 raw=Path(path).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=PINS[key]: raise ValueError('source hash mismatch: '+key)
 return raw.decode('utf-8-sig')
def rho(x,y):
 def rank(v):return [Fraction(2*sum(z<w for z in v)+sum(z==w for z in v)+1,2) for w in v]
 a,b=rank(x),rank(y); aa=sum(a)/len(a); bb=sum(b)/len(b)
 n=sum((v-aa)*(w-bb) for v,w in zip(a,b)); d=sum((v-aa)**2 for v in a)*sum((v-bb)**2 for v in b)
 return float(n)/math.sqrt(float(d)) if d else None
def pair_counts(ids,ref,score,topic,scope):
 c=Counter()
 for i,a in enumerate(ids):
  for b in ids[i+1:]:
   same=topic[a]==topic[b]
   if (scope=='within' and not same) or (scope=='across' and same):continue
   x=ref[a]-ref[b]; y=score[a]-score[b]
   c['reference_tie' if x==0 else 'method_tie' if y==0 else 'agree' if x*y>0 else 'oppose']+=1
 den=c['agree']+c['oppose']+c['method_tie']
 return {'pairs':sum(c.values()),'reference_ties':c['reference_tie'],'agree':c['agree'],
  'oppose':c['oppose'],'method_ties':c['method_tie'],'strict_reference_pairs':den,
  'half_tie_credit':(c['agree']+c['method_tie']/2)/den if den else None}
human=list(csv.DictReader(load(sys.argv[1],'human').splitlines()))
models=list(csv.DictReader(load(sys.argv[2],'models').splitlines()))
mapping=json.loads(load(sys.argv[3],'mapping')); profiles=json.loads(load(sys.argv[4],'profiles'))
length=json.loads(load(sys.argv[5],'length'))
refs=defaultdict(lambda:defaultdict(list)); ids=[]; topics={}
for row in human:
 case=TOPICS[row['TOPIC']]+'_'+row['TONE'].strip().strip('"').lower(); ids.append(case);topics[case]=TOPICS[row['TOPIC']]
 for field in ('O_Enjoyment','V_Style'):refs[case][field].append(Fraction(row[field]))
assert len(human)==115 and len(refs)==12
refs={case:{axis:sum(v)/len(v) for axis,v in fields.items()} for case,fields in refs.items()}
cases=sorted(refs); membership=defaultdict(set)
for r in mapping['source_row_memberships']:membership[ids[r['source_row_position']-1]].add(r['story_id'])
assert set(membership)==set(cases) and all(len(x)==1 for x in membership.values())
qsf={k:next(iter(v)) for k,v in membership.items()}; assert len(set(qsf.values()))==12
length_by_qsf={'qsf-'+r['story_sha256'][:24]:r['whitespace_tokens'] for r in length['cases']}
assert set(qsf.values())==set(length_by_qsf)
methods={}
for arm in ('hbq','ttcw14'):
 values={r['story_id']:r['score'] for r in profiles['profiles'] if r['arm']==arm and isinstance(r['score'],(int,float))}
 assert set(values)==set(qsf.values())
 methods[arm]={case:values[qsf[case]] for case in cases}
methods['whitespace_tokens']={case:length_by_qsf[qsf[case]] for case in cases}
for row in models:
 key='author:'+row['model_label']+'|'+row['model_id'];case=row['story_id']
 methods.setdefault(key,{})[case]={'O_Enjoyment':int(row['enjoyment']),'V_Style':int(row['stylistic_quality'])}
assert len(methods)==23 and all(set(v)==set(cases) for v in methods.values())
out={}
for method, values in sorted(methods.items()):
 out[method]={}
 for axis in ('O_Enjoyment','V_Style'):
  score={case:(values[case][axis] if method.startswith('author:') else values[case]) for case in cases}
  ref={case:refs[case][axis] for case in cases}
  out[method][axis]={'rho':rho([ref[c] for c in cases],[score[c] for c in cases]),
    **{scope:pair_counts(cases,ref,score,topics,scope) for scope in ('within','across','all')}}
for arm,expected in [('hbq',(-0.007005264683383462,-0.0736847)),('ttcw14',(0.2234169,0.1882845))]:
 for axis,want in zip(('O_Enjoyment','V_Style'),expected):assert abs(out[arm][axis]['rho']-want)<1e-6
joint={}; reference_axis_order=Counter()
for i,a in enumerate(cases):
 for b in cases[i+1:]:
  if topics[a]!=topics[b]:continue
  x=refs[a]['O_Enjoyment']-refs[b]['O_Enjoyment'];y=refs[a]['V_Style']-refs[b]['V_Style']
  reference_axis_order['tie' if x==0 or y==0 else 'same' if x*y>0 else 'opposite']+=1
for axis in ('O_Enjoyment','V_Style'):
 counts=Counter()
 for i,a in enumerate(cases):
  for b in cases[i+1:]:
   if topics[a]!=topics[b]:continue
   y=refs[a][axis]-refs[b][axis];c=methods['hbq'][a]-methods['hbq'][b];w=methods['whitespace_tokens'][a]-methods['whitespace_tokens'][b]
   if y==0 or c==0 or w==0:counts['at_least_one_tie']+=1;continue
   counts[('cwr_correct' if c*y>0 else 'cwr_wrong')+'_'+('words_correct' if w*y>0 else 'words_wrong')]+=1
 joint[axis]=dict(counts)
print(json.dumps({'stories':12,'topics':3,'reader_rows':115,'methods':out,'within_cwr_vs_words':joint,
                  'within_reference_axis_order':dict(reference_axis_order)},indent=2,allow_nan=False))
