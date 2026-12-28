"""Verify delta against its sibling bank without loading any model."""
from pathlib import Path
from collections import Counter
import json,hashlib,gzip,sys
if not __debug__:raise SystemExit('Run without -O')
here=Path(__file__).resolve().parent
old=Path(sys.argv[1])if len(sys.argv)>1 else here.parent/'eontropy-qwen-grading-bank-20261228'
def H(b):return hashlib.sha256(b if type(b)==bytes else b.encode()).hexdigest()
def J(p):return json.loads((here/p).read_bytes())
def rows(p):return list(map(json.loads,gzip.open(p)))
for line in (here/'SHA256SUMS').read_text().splitlines():
 h,n=line.split('  ',1);assert H((here/n).read_bytes())==h
s=J('stats.json');src=old/'works.jsonl.gz';cat=old/'criteria.json'
assert H(src.read_bytes())==s['inputs']['parent_works']and H(cat.read_bytes())==s['inputs']['criteria']
bundle=json.loads(cat.read_bytes())['prose.short_story']
works={x['work']:x for x in rows(src)}
used={x['work']for x in rows(old/'graded.jsonl.gz')}
r=rows(here/'graded.jsonl.gz');g={x['work']:x for x in r};cnt=Counter()
assert len(g)==len(r)==s['released']['reports']and not used.intersection(g)
for k,x in g.items():
 d=works[k];assert d['text_sha256']==x['text_sha256']and d['brief_sha256']==x['brief_sha256'] and d['family']==x['family']
 assert x['criteria_sha256']==bundle['ordered_sha256']and x['status']=='SCORED'and x['coverage']==1
 assert len(x['states'])==len(x['mask'])==len(x['confidence'])==len(bundle['questions'])==178
 assert ''.join('1'if v in 'YN'else '0' for v in x['states'])==x['mask']
 assert all(i<=j for i,j in zip(x['uncapped_section_mask'],x['mask'],strict=True))
 assert x['direct']['use_for_fit'] is False
 cnt.update(x['states'])
seen=set()
for a in rows(here/'answers.jsonl.gz'):
 w=a['work'];x=g[w];k=a['slot'];assert w in works and 'text'in works[w]
 assert (w,k)not in seen;seen.add((w,k))
 assert x['app']==a['head']and x['model_sha256']==a['model']
 assert a['body_sha']==(x['direct_request_sha256'] if k=='direct'else x['request_hashes'][int(k)])
 raw=json.loads(a['answer'])
 if k=='direct':assert raw['rating']==x['direct']['rating']
 else:
  for sec in x['sections']:
   if sec['packet'].split('_')[-1]!=k:continue
   z=raw['s'+str(sec['section'])];assert z['evidence']==sec['observation']
   for i in range(sec['n']):assert {'YES':'Y','NO':'N','NA':'X','UNKNOWN':'U'}[z['q'+str(i+1)]]==x['states'][sec['first']+i]
assert len(seen)==s['released']['raw_messages']==7*sum('text'in works[w]for w in g)
t=J('independent.json');links=J('contrast.json');signed=Counter();changes=set()
assert sorted(a['record_index']for a in links)==list(range(len(t['records'])))
for a in links:
 x=g[a['work']];z=t['records'][a['record_index']];role=t['sessions'][z['session']]
 assert role['native']=='gpt-6.2-sol' and role['effort']=='high' and x['app']==t['revision']
 assert z['artifact_sha256_utf8']==x['text_sha256']and z['brief_sha256_utf8']==x['brief_sha256']
 j,=[i for i,q in enumerate(bundle['questions'])if z['criterion']==a['criterion']==q['id'] and a['question_sha256']==q['sha256']]
 assert a['qwen']==x['states'][j] and a['after']==x['mixed']['states'][j]==z['verdict'][0]
 assert not z['masked'] and z['verified_spans']>0
 changes.add((x['work'],j));signed[a['qwen'],a['after']]+=1
for w,x in g.items():
 if 'mixed'in x:
  assert all(a==b or (w,j)in changes for j,(a,b)in enumerate(zip(x['states'],x['mixed']['states'],strict=True)))
print(len(g),'development reports',dict(cnt),len(seen),'returned messages')
print('Public (local, independent) sign counts',signed)
