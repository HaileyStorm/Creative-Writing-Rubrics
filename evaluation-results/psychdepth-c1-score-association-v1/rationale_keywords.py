import collections,hashlib,json,pathlib,re,sys
v=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);r=v/'psychdepth-practical-20261208';inp=v/'psychdepth-input-extractor-20261203/inputs-v1'
def load(p,h):
 raw=p.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=h:raise ValueError('changed input '+p.name)
 return json.loads(raw)
ix=load(v/'psychdepth-checkpoint-index-v1.json','5668b494a0bd0d7b5b89d0273ba54bf134430181740401c6cf39d557082a4d62');m=load(inp/'manifest.json','ca78a0ed227116f18be2eddd5a7d7722b1eeebff883e5c87e6d6be10f24cf7a2');fields={e['ordinal']:e['fields']['text'] for e in m['entries']}
qids={'core.mechanics_and_presentation.cleanliness','core.mechanics_and_presentation.typography'}
pattern=re.compile(r'encoding|encoded|control character|malformed|stray character|character artifact|invalid character|garbled|rendered|special character|non.printing',re.I)
counts=collections.defaultdict(collections.Counter)
for c in ix['cases']:
 n=c['case'];f=fields[n];raw=(inp/f['relative_path']).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=f['UTF8_file']['sha256']:raise ValueError('changed story input')
 group='c1' if any(128<=ord(x)<=159 for x in raw.decode('utf8')) else 'clean';found=set()
 for b in (x for x in ix['batch_positions'] if x['case']==n):
  data=load(r/f'case-{n:03d}/cwr-run/responses/batch-{b["batch"]:04d}.json',b['checkpoint_sha256'])
  for q in data['normalized_verdicts']:
   if q['question_id'] not in qids:continue
   if q['question_id'] in found:raise ValueError('duplicate question')
   found.add(q['question_id']);counts[group][q['question_id']+':total']+=1
   if pattern.search(q['note']):counts[group][q['question_id']+':keyword_match']+=1
 if found!=qids:raise ValueError('missing target question')
result={'policy':'psychdepth_c1_rationale_keyword_v1','pattern':pattern.pattern,'groups':{k:dict(sorted(x.items())) for k,x in sorted(counts.items())},'limitations':['Post-hoc approximate keyword search after reviewing three affected cases; not semantic classification.','Checkpoint notes are model-supplied explanations, not verified causal mechanisms or independent evidence.','No counterfactual rejudge, alternate-decoding result, author intent or reader-presentation inference.']}
raw=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode()
with out.open('xb') as f:f.write(raw)
print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),**result}))
