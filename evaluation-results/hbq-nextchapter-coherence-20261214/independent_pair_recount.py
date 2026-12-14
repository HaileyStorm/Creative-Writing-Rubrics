import json,itertools,collections
from fractions import Fraction as F
p=json.load(open('predictions-v1.private.json',encoding='utf8'))['cases']
r=json.load(open('references-released_scalar_coherence_v1.private.json',encoding='utf8'))['cases']
a=json.load(open('aggregate-released_scalar_coherence_v1.json',encoding='utf8'))['populations']
groups=collections.defaultdict(list)
for x,y in zip(p,r,strict=True):
 assert (x['ordinal'],x['case_id'],x['population'],x['context_ordinal'])==(y['ordinal'],y['case_id'],y['population'],y['context_ordinal'])
 if x['canonical'] is None or x['confidence_projection'] is None or y['state']!='accepted': continue
 groups[(x['population'],x['context_ordinal'])].append((x,y))
for pop in a:
 totals=collections.Counter(); per=collections.defaultdict(list)
 for (g,c),items in groups.items():
  if g!=pop: continue
  vals=collections.defaultdict(list)
  for (x,y),(u,v) in itertools.combinations(items,2):
   h=F(y['target'])-F(v['target'])
   if not h: totals['human_ties']+=1; continue
   totals['strict_pairs']+=1
   for key in ('canonical','confidence_projection','direct','shorter_word_count','all_tie'):
    d=F(0) if key=='all_tie' else (F(u['words'])-F(x['words']) if key=='shorter_word_count' else F(str(x[key]))-F(str(u[key])))
    sign=h*d
    totals[key+'_ties']+=int(sign==0)
    vals[key].append(F(1) if sign>0 else F(1,2) if sign==0 else F(0))
  for key,vv in vals.items(): per[key].append(sum(vv,F(0))/len(vv))
 assert totals['human_ties']==a[pop]['human_ties'] and totals['strict_pairs']==a[pop]['strict_pairs']
 for key,values in per.items():
  credit=sum(values,F(0))/len(values)
  assert abs(float(credit)-a[pop]['methods'][key]['equal_context_mean_credit'])<1e-8
  assert totals[key+'_ties']==a[pop]['methods'][key]['model_tie']
  print(pop,key,str(credit),'ties',totals[key+'_ties'])
 print(pop,'strict',totals['strict_pairs'],'reference ties',totals['human_ties'])
