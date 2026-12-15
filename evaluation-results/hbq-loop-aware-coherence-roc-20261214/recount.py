"""Independent aggregate recount of the frozen Next Chapter ROC result."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
import argparse,hashlib,json,re,sys
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('private_study',type=Path);R=parser.parse_args().private_study.resolve()
PINS={'predictions-v1.private.json':'474c8a2b401a72ee8f29ce0e91a4a8fd39b8ebba0fbf9371bad2e994579dedde','references-v1.private.json':'50cc0db6e76abdfe011af54665536859342d4453f3c9e0c507b5eff8c6bebb92','prepared-private-v1/plan.json':'2cfa5b8e60fe384da2e25810e1caafcd7b8174e2d881f401929ae695543f7c39','aggregate-v1.json':'0a03081ff8c53ffb90598812a93eb13e4145451a5ae229663a5d19e239c9c77b'}
def load(name):
 raw=(R/name).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=PINS[name]:raise ValueError('Changed '+name)
 return json.loads(raw)
pred=load('predictions-v1.private.json');refs=load('references-v1.private.json');plan=load('prepared-private-v1/plan.json');aggregate=load('aggregate-v1.json')
if pred['completed_cases']!=96 or pred['replayed_native_receipts']!=288:raise ValueError('Prediction scope')
rows=[]
for a,b,c in zip(pred['rows'],refs['cases'],plan['cases'],strict=True):
 for key in ('ordinal','population','stratum','context_ordinal','case_id','story_sha256','condition_sha256'):
  if a[key]!=b[key] or b[key]!=c[key]:raise ValueError('Case mismatch')
 if b['state']!='accepted':raise ValueError('Reference unavailable')
 raw=(R/'inputs-private-v1'/c['story_path']).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=c['story_sha256']:raise ValueError('Story bytes differ')
 text=raw.decode('utf8');words=text.split()
 if len(words)!=a['words']:raise ValueError('Word count differs')
 tokens=re.findall(r"\w+(?:['\u2019]\w+)?",text.casefold(),flags=re.UNICODE);freq=Counter(zip(tokens,tokens[1:],tokens[2:],tokens[3:])); total=sum(freq.values())
 if total==0:raise ValueError('No four-token windows')
 repeat=Fraction(sum(n-1 for n in freq.values()),total)
 rows.append({'population':a['population'],'stratum':a['stratum'],'context':a['context_ordinal'],'target':Fraction(b['target']),
              'candidate':Fraction(str(a['candidate']['score'])),'baseline':Fraction(str(a['baseline']['score'])),
              'canonical':Fraction(str(a['cwr']['canonical'])),'shorter':-len(words),'lower_repetition':-repeat})
def sgn(x):return (x>0)-(x<0)
def check(grouped,methods,reported):
 counts=Counter();sums={name:[] for name in methods}
 for cases in grouped.values():
  local={name:[] for name in methods}
  for a,b in combinations(cases,2):
   ref=sgn(a['target']-b['target'])
   if not ref:counts['reference_ties']+=1;continue
   counts['strict_pairs']+=1
   for name in methods:
    comp=sgn(a[name]-b[name])*ref;key='correct' if comp>0 else 'wrong' if comp<0 else 'ties'
    counts[name+'_'+key]+=1;local[name].append(Fraction(1 if comp>0 else 0) if comp else Fraction(1,2))
  for name in methods:
   if local[name]:sums[name].append(sum(local[name],Fraction())/len(local[name]))
 if sum(map(len,grouped.values()))!=reported['common_cases'] or len(grouped)!=reported['evaluable_contexts']:raise ValueError('Group scope mismatch')
 for key in set(counts)|set(reported['counts']):
  if counts[key]!=reported['counts'].get(key,0):raise ValueError('Pair counts mismatch: '+key)
 for name in methods:
  value=sum(sums[name],Fraction())/len(sums[name])
  if abs(float(value)-reported['equal_context_credit'][name])>1e-12:raise ValueError('Weighted credit mismatch')
 return {name:str(sum(sums[name],Fraction())/len(sums[name])) for name in methods}
def grouped(rs):
 out=defaultdict(list)
 for x in rs:out[x['context']].append(x)
 return out
result={}
for pop in ('crowdsource','inhouse'):
 s=[x for x in rows if x['population']==pop];p=aggregate['populations'][pop]
 if len(s)!=48 or len(grouped(s))!=8:raise ValueError('Population size mismatch')
 main=check(grouped(s),('candidate','baseline','shorter','lower_repetition'),p['direct_comparison'])
 can=check(grouped(s),('candidate','baseline','canonical'),p['canonical_subset_comparison'])
 strata={}
 for tag in ('high_repetition','remaining_hash'):
  subset=[x for x in s if x['stratum']==tag]
  if len(subset)!=24 or len(grouped(subset))!=4:raise ValueError('Stratum differs')
  strata[tag]=check(grouped(subset),('candidate','baseline','shorter','lower_repetition'),p['strata'][tag])
 if pop=='crowdsource' and p['practical_screen']['passes']!=(Fraction(main['candidate'])-Fraction(main['baseline'])>=Fraction(1,20)):raise ValueError('Practical screen mismatch')
 result[pop]={'main':main,'canonical':can,'strata':strata,'strict_pairs':p['direct_comparison']['counts']['strict_pairs'],'reference_ties':p['direct_comparison']['counts']['reference_ties'],'practical_screen':p['practical_screen']}
raw=(json.dumps({'policy':'independent_roc_recount_v1','aggregate_sha256':PINS['aggregate-v1.json'],'populations':result},sort_keys=True,indent=2)+'\n').encode()
sys.stdout.buffer.write(raw)
