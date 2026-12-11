"""Descriptive within-triplet agreement for saved corpus-3 reader choices."""
from collections import Counter,defaultdict
from hashlib import sha1,sha256
from itertools import combinations
from pathlib import Path
import csv,io,json,zipfile
R=Path(__file__).resolve().parent
BLOBS={'excerpts-corpus-3.csv':'831cd144bdc90c45c0fdee4e5ae581f220dc6e46','cleaned-corpus-3.zip':'3b37d281297ddf1104da6a87b529154d4010cb6b'}
def h(b):return sha256(b).hexdigest()
def get(name):
 b=(R/name).read_bytes()
 if sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=BLOBS[name]:raise ValueError('source blob mismatch')
 return b

def main():
 prior=(R/'corpus3-text-join-v2.json').read_bytes()
 if h(prior)!='1931061caa7e6fe9f861bc1a46a3423237eec357cc421fb9a3ea0ddb305e32ee':raise ValueError('join report mismatch')
 eraw=get('excerpts-corpus-3.csv'); zraw=get('cleaned-corpus-3.zip')
 ex=list(csv.reader(io.StringIO(eraw.decode('utf-8-sig'),newline='')))
 texts={x[2] for x in ex}
 if len(ex)!=56 or len(texts)!=56:raise ValueError('excerpt inventory mismatch')
 units=defaultdict(list);triplets={};flags=Counter()
 with zipfile.ZipFile(io.BytesIO(zraw)) as z,z.open(z.namelist()[0]) as f:
  for row in csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')):
   if len(row)!=35:raise ValueError('row shape')
   flag=row[2].casefold()
   if flag not in ('true','false'):raise ValueError('unknown flag')
   flags[flag]+=1
   if flag=='true':continue
   if not all(row[i] in texts for i in (31,32,33)):raise ValueError('text mismatch')
   triplet=tuple(h(row[i].encode()) for i in (31,32,33))
   if row[0] in triplets and triplets[row[0]]!=triplet:raise ValueError('unit mismatch')
   triplets[row[0]]=triplet
   choice=row[19].strip()
   units[row[0]].append((choice,row[9]))
 if flags['false']!=11090 or flags['true']!=2963 or len(units)!=1680:raise ValueError('scope mismatch')
 counts=Counter();total_same=total_pairs=0;mean_sum=0.0;included=0
 for rows in units.values():
  if len({x[1] for x in rows})!=len(rows):counts['units_with_repeated_worker_id']+=1
  if any(x[0] not in ('2','3') for x in rows):counts['units_unrecognized_choice']+=1;continue
  n=len(rows)
  if n<2:counts['units_fewer_than_two_votes']+=1;continue
  c=Counter(x[0] for x in rows)
  same=sum(k*(k-1)//2 for k in c.values()); pairs=n*(n-1)//2
  total_same+=same;total_pairs+=pairs;mean_sum+=same/pairs;included+=1
  if c['2']==c['3']:counts['units_tied']+=1
  elif max(c.values())==n:counts['units_unanimous']+=1
  else:counts['units_nonunanimous_majority']+=1
 out={'policy':'literary_style_corpus3_reader_agreement_v1','source_join_sha256':h(prior),
  'excerpt_sha256':h(eraw),'cleaned_archive_sha256':h(zraw),'non_golden_rows':flags['false'],'golden_rows_excluded':flags['true'],
  'units_total':len(units),'units_included':included,'counts':dict(sorted(counts.items())),
  'matching_within_unit_pairs':total_same,'within_unit_vote_pairs':total_pairs,
  'pooled_pair_agreement':total_same/total_pairs if total_pairs else None,
  'equal_unit_mean_pair_agreement':mean_sum/included if included else None,
  'limits':['Released cleaned judgments only: filter and worker selection can bias the sample.',
   'Repeated workers and excerpts make pairs and units dependent; no confidence interval or population inference.',
   'Style similarity is not quality; two-choice agreement includes chance agreement and cannot establish accuracy.',
   'Outcomes were read from previously exposed development data; no individual choice, text, comments or worker identity is output.']}
 raw=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode()
 with (R/'corpus3-reader-agreement-v1.json').open('xb') as f:f.write(raw)
 print(json.dumps({'sha256':h(raw),**out},sort_keys=True))
if __name__=='__main__':main()
