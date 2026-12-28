"""Run from a checkout with the two adjacent independent development files."""
from pathlib import Path
from collections import Counter
from math import isclose
import json, gzip, hashlib, sys
base=Path(__file__).resolve().parent
sibling=Path(sys.argv[1]) if len(sys.argv)>1 else base.parent/'eontropy-independent-sol-20261228'
def h(b):return hashlib.sha256(b.encode('utf8') if isinstance(b,str) else b).hexdigest()
def j(n):return json.loads((base/(n+'.json')).read_bytes())
def rows(n):
 with gzip.open(base/(n+'.jsonl.gz'))as f:yield from map(json.loads,f)
if not __debug__:raise SystemExit('Run without -O')
if (base/'SHA256SUMS').exists():
 for line in (base/'SHA256SUMS').read_text().splitlines():
  a,n=line.split('  ',1);assert h((base/n).read_bytes())==a,n
works={}
for r in [*rows('works'),*rows('shared-character-by-sa')]:
 k=r['work'];assert k not in works;works[k]=r
 if 'members'in r:
  assert all(x in works for x in r['members'])
  assert h(json.dumps(r['members'],separators=(',',':')))==k
 elif 'text'in r:
  assert h(r['text'])==r['text_sha256'] and h(r['brief'])==r['brief_sha256'] and h(r['brief']+'\0'+r['text'])==k
  if 'context'in r:assert h(r['context'])==r['context_sha256']
 else:assert r['source']=='WPB'
criteria=j('criteria');primary={};patched={};seen=set();states=Counter();kinds=Counter()
for r in rows('graded'):
 w=r['work'];assert w in works
 d=criteria[r['bundle']];assert d['ordered_sha256']==r['criteria_sha256']
 assert len(d['questions'])==len(r['states'])==len(r['mask'])==len(r['confidence'])
 assert ''.join('1' if x in 'YN' else '0' for x in r['states'])==r['mask']
 key=r['report_sha256'],r['raw_verdict_sha256'];assert key not in seen;seen.add(key)
 kinds[r['role'],r['status']]+=1
 if r['role']=='weak':states.update(r['states'])
 if r['study'] in ('plusfull','plusfull-targeted'):
  (primary if r['study']=='plusfull'else patched)[w]=r
for name in ('answers','screens','targeted','addressed'):
 for r in rows(name):
  k=r['work'];assert all(i in works for i in (k if isinstance(k,list)else [k]))
  if name=='answers':assert 'members'in works[k] or 'text'in works[k]
  if name=='addressed'and 'text'in works[k]:
   for z in r['observations']:
    for sp in z['offsets']:assert h(works[k]['text'][sp['start']:sp['end']])==sp['quote_sha']
print('Report counts',kinds,'Qwen positions',states)
a=j('alignment');cal=j('calibration');c=j('contrast')
assert len(cal['sol27'])==27 and len(set(cal['sol27']+cal['extra18']))==45
for n in ('dev','held_medium'):
 d=a[n];ss=[0.,0.];cn=Counter()
 for leaf,pred,obs,m,p0,p,count in d['cells']:
  assert isclose(p,(4*p0+m)/(4+m)) # every admitted calibration reference passed
  cn[pred,obs]+=count
  for i,x in enumerate([p0,p]):ss[i]+=count*(x-int(obs=='YES'))**2
 t=d['totals'];assert sum(cn.values())==t['n'] and (cn['YES','YES']+cn['NO','NO'])==t['correct']
 for v,key in zip(ss,['p0','p']):assert isclose(v/t['n'],t['brier'][key])
 print(n,'(local, reference)',cn,'Brier',[round(v/t['n'],6)for v in ss])
for name in ('constrained_none','constrained_sol27','constrained_sol45'):
 print(name,'archived family MAE before and after tail refit',a[name]['mae'],a[name]['refit_mae'])
def external(name,sha):
 b=(sibling/name).read_bytes();assert h(b)==sha;return json.loads(b)
ref=external(Path(c['manifest']).name,c['sha256']);matches=Counter();cells=set()
for z in c['rows']:
 w=z['work'];s=ref['records'][z['record_index']];session=ref['sessions'][s['session']]
 x=primary[w];y=patched[w];b=works[w];qs=criteria[x['bundle']]['questions']
 assert (s['artifact_sha256_utf8'],s['brief_sha256_utf8'])==(b['text_sha256'],b['brief_sha256'])
 assert x['app']==ref['revision']==y['app']==c['revision']and x['bundle']==ref['bundle']==y['bundle']
 idx,=[i for i,k in enumerate(qs)if k['id']==s['criterion']==z['criterion']and k['sha256']==z['criterion_sha256']]
 assert x['states'][idx]==z['qwen']and y['states'][idx]==z['after']
 key=w,s['criterion']
 if session['native']=='gpt-6.2-sol':
  assert key not in cells;cells.add(key);matches[s['verdict'],z['qwen']]+=1
  assert z['after']==(z['qwen'] if s['masked']else s['verdict'][0])
 else:assert session['native']=='gpt-6.3-astra'and key in cells
print('Selected contrast cells (Sol, Qwen)',matches)
ref=external('targeted-english-fiction-plus.json',a['provenance']['plusbank/independent.json'])
lookup={(x['artifact_sha256_utf8'],x['brief_sha256_utf8'],ref['questions'][i]):v for x in ref['records']if ref['sessions'][x['session']]['model']=='gpt-6.2-sol'for i,v,_,_,masked in x['items']if not masked}
joint=Counter()
for r in rows('addressed'):
 if r['screen_version']!='coldplus':continue
 for o in r['observations']:
  v=lookup.get((r['source_sha'],r['brief_sha'],o['criterion']))
  if v and o['verdict']in ('YES','NO'):joint[v,o['verdict']]+=1
print('Cold same-draft signed overlap',joint)
assert joint=={('YES','YES'):44}
