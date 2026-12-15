"""Post-hoc comparison against held-out individual poetry readers."""
import argparse,collections,hashlib,io,itertools,json,random,zipfile
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET

PRED='2ac0e25e51f05994005514d7ded8e1caf28eccfa448f5a5d439813f9a1a47e47'
SOURCE='3a3509c775e7ba010e81c2eebbab7482eec76258f7b0bbeccab00315b25959f7'
REF='820644d012289f40cf6179aa2771c97a81e42aa37e5aafbe57f51afa9a68e208'
N='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def load(p,sha):
 raw=p.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError('Changed input')
 return raw

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--predictions',type=Path,required=True);ap.add_argument('--reference',type=Path,required=True);ap.add_argument('--source',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 pred=json.loads(load(a.predictions,PRED));ref=json.loads(load(a.reference,REF));source=load(a.source,SOURCE)
 if ref.get('prediction_sha256')!=PRED:raise ValueError('Reference binding differs')
 prows=pred['rows'];preds={x['ordinal']:x for x in prows};rrows=ref['rows'];refs={x['ordinal']:x for x in rrows}
 if len(prows)!=25 or len(rrows)!=25 or set(preds)!=set(range(1,26)) or set(refs)!=set(preds):raise ValueError('Poem mapping differs')
 rawrecords=[]
 with zipfile.ZipFile(io.BytesIO(source)) as z,z.open('xl/worksheets/sheet1.xml') as f:
  for _,row in ET.iterparse(f,events=('end',)):
   if row.tag!=N+'row':continue
   if row.get('r')!='1':
    cells={}
    for c in row.findall(N+'c'):
     col=''.join(ch for ch in c.get('r','') if ch.isalpha())
     if col in {'A','B','H'}:cells[col]=(c.get('t'),c.findtext(N+'v'))
    if not all(k in cells for k in ('A','B')) or any(cells[k][0] not in (None,'n') for k in ('A','B')):raise ValueError('Unexpected participant or poem field')
    rawrecords.append((cells['A'][1],cells['B'][1],cells.get('H')))
   row.clear()
 counts=collections.Counter((p,q) for p,q,_ in rawrecords)
 if len(rawrecords)!=2400 or len({p for p,_,_ in rawrecords})!=96 or len(counts)!=2398:raise ValueError('Reference geometry differs')
 people=collections.defaultdict(dict);by_poem=collections.defaultdict(list);duplicates=invalid=0
 for p,q,cell in rawrecords:
  if counts[p,q]!=1:duplicates+=1;continue
  if cell is None or cell[0] not in (None,'n') or cell[1] is None:invalid+=1;continue
  try:v=Fraction(cell[1]); q=int(q)
  except (ValueError,ZeroDivisionError):invalid+=1;continue
  if v.denominator!=1 or not 1<=v<=7:invalid+=1;continue
  people[p][q]=v;by_poem[q].append(v)
 if duplicates!=4 or set(by_poem)!=set(preds):raise ValueError('Unexpected filtered inputs')
 for q,vals in by_poem.items():
  if Fraction(sum(vals),len(vals))!=Fraction(refs[q]['vividness_mean']):raise ValueError('Reference mean mismatch')
 totals={q:(sum(v),len(v)) for q,v in by_poem.items()}
 methods=('cwr','direct','word_count','leave_one_reader_out_mean')
 pooled={m:collections.Counter() for m in methods};macro={m:[] for m in methods};mae={m:[] for m in ('direct','leave_one_reader_out_mean','fixed_midpoint')};reader_ties=0
 for person,observed in people.items():
  value={}
  for q,h in observed.items():
   row=preds[q];total,n=totals[q]
   if type(row['direct'])!=int or not 1<=row['direct']<=7 or n<2:raise ValueError('Invalid prediction or peer coverage')
   value[q]={'cwr':Fraction(str(row['cwr']['canonical'])),'direct':Fraction(row['direct']),'word_count':Fraction(row['words']),'leave_one_reader_out_mean':(total-h)/(n-1)}
   for k in ('direct','leave_one_reader_out_mean'):mae[k].append(abs(value[q][k]-h))
   mae['fixed_midpoint'].append(abs(4-h))
  per={m:collections.Counter() for m in methods}
  for x,y in itertools.combinations(sorted(observed),2):
   hr=(observed[x]>observed[y])-(observed[x]<observed[y])
   if hr==0:reader_ties+=1;continue
   for m in methods:
    pr=(value[x][m]>value[y][m])-(value[x][m]<value[y][m])
    per[m]['tie' if pr==0 else 'agree' if pr==hr else 'oppose']+=1
  for m in methods:
   pooled[m].update(per[m]);n=sum(per[m].values())
   if n:macro[m].append(Fraction(2*per[m]['agree']+per[m]['tie'],2*n))
 def describe(c):
  n=sum(c.values());return {'strict_reader_pair_slots':n,'agree':c['agree'],'oppose':c['oppose'],'model_ties':c['tie'],'pooled_credit':float(Fraction(2*c['agree']+c['tie'],2*n))}
 if any(len(macro[m])!=96 for m in methods):raise ValueError('Reader has no strict pairs')
 rng=random.Random(20261216);boot=[]
 for _ in range(2000):
  ix=[rng.randrange(96) for __ in range(96)]
  boot.append(float(sum(macro['direct'][i]-macro['leave_one_reader_out_mean'][i] for i in ix)/96))
 boot.sort()
 out={'policy':'chaudhuri_reader_level_posthoc_v1','source_sha256':SOURCE,'prediction_sha256':PRED,'reference_sha256':REF,'participants':len(people),'poems':len(by_poem),'valid_singleton_ratings':sum(len(x) for x in people.values()),'duplicate_rows_excluded':duplicates,'invalid_singleton_ratings':invalid,'reader_tied_pair_slots':reader_ties,'methods':{m:{**describe(pooled[m]),'equal_reader_credit':float(sum(macro[m])/len(macro[m]))} for m in methods},'individual_rating_mae':{m:float(sum(v)/len(v)) for m,v in mae.items()},'direct_minus_peer_equal_reader_credit':float(sum(a-b for a,b in zip(macro['direct'],macro['leave_one_reader_out_mean']))/96),'conditional_reader_bootstrap_direct_minus_peer_95':[boot[49],boot[1949]],'individual_records_output':False,'limitations':['Post-hoc analysis of exposed development data; same fixed poems and direct model outputs for all readers.','Peer prediction averages all other available readers for each poem and is not a single-reader estimate or a human ceiling.','Reader bootstrap conditions on these poems and the observed peer means; overlapping reader-poem pairs are dependent.','Reader and model presentation differ; source text rights and historical display remain qualified.']}
 raw=(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
 with a.output.open('xb') as f:f.write(raw)
 print(json.dumps(out,indent=2,sort_keys=True));print('aggregate_sha256',hashlib.sha256(raw).hexdigest())
if __name__=='__main__':main()
