"""Run in a checkout with the parent bank and second batch next to this one."""
from pathlib import Path
from collections import Counter
import json,hashlib,gzip,sys
if not __debug__:raise SystemExit('Run without -O')
d=Path(__file__).resolve().parent
root,prior=sys.argv[1:] or [d.parent/'eontropy-qwen-grading-bank-20261228',d.parent/'eontropy-qwen-fiction-20261228']
root,prior=map(Path,(root,prior))
def J(p):return json.loads(p.read_bytes())
def H(b):return hashlib.sha256(b if type(b)==bytes else b.encode()).hexdigest()
def records(path,table):return list(map(json.loads,gzip.open(path/(table+'.jsonl.gz'))))
for ln in (d/'SHA256SUMS').read_text().splitlines():
 h,key=ln.split('  ',1);assert H((d/key).read_bytes())==h
s=J(d/'stats.json');x=s['inputs']
for p,name in [(root/'works.jsonl.gz','parent_works'),(root/'graded.jsonl.gz','parent_grades'),(root/'criteria.json','criteria'),(prior/'graded.jsonl.gz','sequel_grades')]:
 assert H(p.read_bytes())==x[name]
book=J(root/'criteria.json')['prose.short_story']
works={r['work']:r for r in records(root,'works')}
pair=Counter()
for r in records(d,'works'):
 assert r['work']not in works
 assert H(r['text'])==r['text_sha256']and H(r['brief'])==r['brief_sha256']and H(r['brief']+'\0'+r['text'])==r['work']
 works[r['work']]=r;pair[r['pair']]+=1
assert all(v==2 for v in pair.values())
past={r['work']for p in (root,prior)for r in records(p,'graded')}
g={};cnt=Counter()
for r in records(d,'graded'):
 k=r['work'];w=works[k]
 assert k not in g and k not in past
 assert H(w['text'])==r['text_sha256']and H(w['brief'])==r['brief_sha256']and w['family']==r['family']
 assert r['status']=='SCORED' and r['coverage']==1 and r['criteria_sha256']==book['ordered_sha256']
 assert len(r['states'])==len(r['mask'])==len(r['confidence'])==len(book['questions'])==178
 assert r['mask']==''.join('1'if x in 'YN'else'0'for x in r['states'])
 assert all(a<=b for a,b in zip(r['uncapped_section_mask'],r['mask'],strict=True))
 assert not r['direct']['use_for_fit']
 g[k]=r;cnt.update(r['states'])
seen=set();checks=Counter()
for a in records(d,'answers'):
 k=a['work'];slot=a['slot'];r=g[k];assert (k,slot)not in seen;seen.add((k,slot))
 assert r['app']==a['head'] and r['model_sha256']==a['model']
 assert a['body_sha']==(r['direct_request_sha256']if slot=='direct'else r['request_hashes'][int(slot)])
 raw=json.loads(a['answer'])
 if slot=='direct':assert raw['rating']==r['direct']['rating'];continue
 for sec in r['sections']:
  if sec['packet'].split('_')[-1]!=slot:continue
  z=raw['s'+str(sec['section'])];assert z['evidence']==sec['observation']
  for j in range(sec['n']):
   assert {'YES':'Y','NO':'N','NA':'X','UNKNOWN':'U'}[z['q'+str(j+1)]]==r['states'][sec['first']+j]
   checks[k]+=1
assert len(g)==s['released']['reports'] and len(seen)==len(g)*7 and all(checks[k]==178 for k in g)
print('Public reports',len(g),'raw replies',len(seen),'positions',dict(cnt))
if (d/'independent.json').exists():
 ref=J(d/'independent.json');cross=J(d/'contrast.json');v=set();signed=Counter()
 assert sorted(t['record_index']for t in cross)==list(range(len(ref['records'])))
 for a in cross:
  x=ref['records'][a['record_index']];r=g[a['work']]
  assert x['artifact_sha256_utf8']==r['text_sha256']and x['brief_sha256_utf8']==r['brief_sha256']and r['app']==ref['revision']
  j,=[i for i,t in enumerate(book['questions'])if x['criterion']==t['id']==a['criterion']and t['sha256']==a['question_sha256']]
  assert a['qwen']==r['states'][j]and a['after']==r['mixed']['states'][j]
  who=ref['sessions'][x['session']]['native']
  if who=='gpt-6.2-sol'and not x['masked']:
   assert a['after']==x['verdict'][0]and x['verified_spans']>0 and (a['work'],j) not in v
   v.add((a['work'],j));signed[a['qwen'],a['after']]+=1
 for k,r in g.items():
  if 'mixed'in r:assert all(l==m or(k,i)in v for i,(l,m)in enumerate(zip(r['states'],r['mixed']['states'],strict=True)))
 print('Targeted signed cells (Qwen, Sol)',signed)
