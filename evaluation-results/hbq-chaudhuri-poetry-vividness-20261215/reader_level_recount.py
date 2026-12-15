"""Independently recount pooled reader-level pair partitions."""
import argparse, collections, hashlib, itertools, json, zipfile
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET
PRED='2ac0e25e51f05994005514d7ded8e1caf28eccfa448f5a5d439813f9a1a47e47'; SOURCE='3a3509c775e7ba010e81c2eebbab7482eec76258f7b0bbeccab00315b25959f7';RESULT='438e762de5a90f6309a339eb03135c1fc713382e91a1b23dbba1a1d4928dbc7f';N='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def data(path,sha):
 raw=path.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError('Input hash differs')
 return raw
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--predictions',type=Path,required=True);p.add_argument('--aggregate',type=Path,required=True);a=p.parse_args()
with zipfile.ZipFile(a.source) as z:root=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
if hashlib.sha256(a.source.read_bytes()).hexdigest()!=SOURCE:raise ValueError('Source differs')
pred=json.loads(data(a.predictions,PRED))['rows'];result=json.loads(data(a.aggregate,RESULT));rows=[]
for row in root.iter(N+'row'):
 if row.get('r')=='1':continue
 cells={''.join(ch for ch in c.get('r','') if ch.isalpha()):c.findtext(N+'v') for c in row.findall(N+'c')}
 rows.append((cells.get('A'),cells.get('B'),cells.get('H')))
counts=collections.Counter((p,q) for p,q,_ in rows);people=collections.defaultdict(dict);poems=collections.defaultdict(dict)
for p,q,h in rows:
 if counts[p,q]!=1 or h is None:continue
 value=Fraction(h)
 if value.denominator!=1 or not 1<=value<=7:continue
 q=int(q);people[p][q]=value;poems[q][p]=value
assert len(people)==96 and sum(len(x) for x in people.values())==2396
pm={x['ordinal']:x for x in pred};out={k:collections.Counter() for k in ('cwr','direct','word_count','leave_one_reader_out_mean')};ties=0
for person,rs in people.items():
 for x,y in itertools.combinations(rs,2):
  h=(rs[x]>rs[y])-(rs[x]<rs[y])
  if not h:ties+=1;continue
  for name in out:
   if name=='leave_one_reader_out_mean':
    def value(q):
     v=poems[q];return (sum(v.values())-v[person])/(len(v)-1)
   elif name=='cwr':
    def value(q):return Fraction(str(pm[q]['cwr']['canonical']))
   else:
    def value(q):return pm[q]['direct' if name=='direct' else 'words']
   d=(value(x)>value(y))-(value(x)<value(y))
   out[name]['model_ties' if d==0 else 'agree' if d==h else 'oppose']+=1
assert ties==result['reader_tied_pair_slots']
for name,counts in out.items():
 target=result['methods'][name]
 assert all(counts[k]==target[k] for k in ('agree','oppose','model_ties'))
 assert sum(counts.values())==target['strict_reader_pair_slots']
print(json.dumps({'status':'matched','methods':len(out),'reader_tied_pair_slots':ties,'strict_reader_pair_slots':sum(out['direct'].values()),'individual_records_output':False},sort_keys=True))
