"""Independently recount pooled expert/peer partitions by story pair."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile
import csv
import json
import sys

root=Path(sys.argv[1]); aggregate=json.loads(Path(sys.argv[2]).read_bytes())
a=root/'ludic-source-20261216';b=root/'ludic-table-entry-suffix-20261216'
def read(path,pin):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=pin:raise ValueError('changed input')
    return raw
fp=json.loads(read(a/'predictions-freeze-v1.json','365862f2e43124bb6c22cda39cc7e0a271f29017e69ca07f6d74fe84291f5c3f'))
fr=json.loads(read(a/'reference-projection-v1.json','b1cb0785617f1b42692f616f4c60f4a6932751b7f75557e13b5a5b487595cf82'))
sp=json.loads(read(b/'combined-predictions-v1.private.json','f4c5026fb0bbafe1aaf42c2bf439290fca371772778acf41c887357b0b13b542'))
sr=json.loads(read(b/'reference-q4-v1.private.json','86add619397fcd45b490afa0e46305d3ba0335bfdb746f4e1cf0afc271c5c709'))
fref={x['item_id']:x for x in fr['cases']};sref={x['item_id']:x for x in sr['rows']};source={x['item_id']:x for x in sp['source_lpi']}
scores={}
for x in fp['cases']:
 r=fref[x['item_id']];values=[x['canonical'],x['direct'],r['author_lpi'],x['word_count']]
 if r['reference_state']=='eligible' and all(v is not None for v in values):scores[x['item_id']]=tuple(map(lambda v:Fraction(str(v)),values))
for x in sp['rows']:
 r=sref.get(x['item_id']);values=[x['cwr']['score'],x['direct']['score'],source[x['item_id']]['author_lpi'],x['words']]
 if r and r['reference_state']=='eligible' and all(v is not None for v in values):scores[x['item_id']]=tuple(map(lambda v:Fraction(str(v)),values))
assert len(scores)==62
archive=read(a/'ludicmetrics_dataset_v1.1.0.zip','8a6eb34c0b27d892257e9fb3003c770d342c44deeefa6b1f16faac92fe8829e0')
with ZipFile(BytesIO(archive)) as z:
 names=[x for x in z.namelist() if x.endswith('/data/human_ratings.csv')];assert len(names)==1;raw=z.read(names[0])
assert sha256(raw).hexdigest()==fr['rating_file_sha256']==sr['expert_member_sha256']
ratings={i:{} for i in scores}; reader=csv.DictReader(StringIO(raw.decode('utf-8-sig'),newline=''))
for row in reader:
 i=row['item_id']
 if i in scores:
  r=row['rater_id'];v=row['overall'];assert r and r not in ratings[i] and v in '1234567' and len(v)==1
  ratings[i][r]=int(v)
tables={mode:{method:Counter() for method in ('cwr','direct','lpi','words','peer')} for mode in ('all_other_experts','same_pair_other_experts')}
counts={mode:Counter() for mode in tables}; signs=lambda x,y:(x>y)-(x<y)
for a_id,b_id in combinations(sorted(scores),2):
 av,bv=ratings[a_id],ratings[b_id]
 for target in av.keys() & bv.keys():
  h=signs(av[target],bv[target])
  for mode in tables:
   counts[mode]['possible']+=1
   if h==0:counts[mode]['ties']+=1;continue
   ap={k:v for k,v in av.items() if k!=target};bp={k:v for k,v in bv.items() if k!=target}
   if mode=='same_pair_other_experts':
    peers=ap.keys()&bp.keys();ap={k:ap[k] for k in peers};bp={k:bp[k] for k in peers}
   if not ap or not bp:counts[mode]['unavailable']+=1;continue
   counts[mode]['strict']+=1
   pred=[signs(x,y) for x,y in zip(scores[a_id],scores[b_id])]
   pred.append(signs(Fraction(sum(ap.values()),len(ap)),Fraction(sum(bp.values()),len(bp))))
   for name,d in zip(tables[mode],pred):tables[mode][name][('tie' if d==0 else 'agree' if d==h else 'oppose')]+=1
for mode in tables:
 expected=aggregate['results'][mode]
 assert [counts[mode][k] for k in ('possible','ties','unavailable','strict')]==[expected[k] for k in ('co_rated_pair_slots','individual_expert_ties','peer_unavailable','strict_common_slots')]
 for name,c in tables[mode].items():
  assert [c[k] for k in ('agree','tie','oppose')]==[expected['methods'][name][k] for k in ('agree','tie','oppose')]
print('Independent story-pair-first recount matches all pooled partitions and denominators; bootstrap not rechecked.')
