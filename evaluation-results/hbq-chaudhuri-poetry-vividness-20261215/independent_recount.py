"""Independently recount matched pair partitions from frozen private rows."""
import hashlib, json
from collections import Counter
from fractions import Fraction
from pathlib import Path

r=Path(__file__).resolve().parent
def load(name, expected):
    raw=(r/name).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=expected:
        raise ValueError('input mismatch')
    return json.loads(raw)
p=load('predictions-v2.private.json','2ac0e25e51f05994005514d7ded8e1caf28eccfa448f5a5d439813f9a1a47e47')
h=load('reference-v1.private.json','820644d012289f40cf6179aa2771c97a81e42aa37e5aafbe57f51afa9a68e208')
l=load('lexical-baseline-v1.private.json','b0a691600e24552afba5d7b77659d52be0d3f28cbd6b38f8d06b370e1d38ae64')
expected=load('analysis-v1.json','537627421e6aa26486fed04521e1154b35037612bcabd89f807bf2ea0a4ef6ed')
pred={x['ordinal']:x for x in p['rows']};human={x['ordinal']:x for x in h['rows']};lex={x['ordinal']:x for x in l['rows']}
if set(pred)!=set(range(1,26)) or set(pred)!=set(human) or set(pred)!=set(lex): raise ValueError('bad IDs')
counts={k:Counter() for k in ('canonical','direct','words','source_ld','source_dsi')}
for i in range(1,26):
 for j in range(i+1,26):
  hi=Fraction(human[i]['vividness_mean']);hj=Fraction(human[j]['vividness_mean'])
  if hi==hj:
   for c in counts.values(): c['reference_ties']+=1
   continue
  def score(k,n):
   q=pred[n]
   value=q['cwr']['canonical'] if k=='canonical' else q['direct'] if k=='direct' else q['words'] if k=='words' else lex[n][k]
   return Fraction(str(value))
  for k,c in counts.items():
   diff=score(k,i)-score(k,j)
   c['ties' if diff==0 else 'agree' if (diff>0)==(hi>hj) else 'opposite']+=1
for k,c in counts.items():
 e=expected['methods_common_pairs'][k]
 for field in ('agree','opposite','ties','reference_ties'):
  if c[field]!=e[field]: raise ValueError('recount mismatch: '+k+' '+field)
print(json.dumps({'matched':len(pred),'strict_pairs':299,'reference_ties':1,'partitions_match':True}))
