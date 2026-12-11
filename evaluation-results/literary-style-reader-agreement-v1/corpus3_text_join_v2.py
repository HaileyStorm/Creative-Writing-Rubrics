"""Check no-outcome corpus-3 triplet joins using repository text bytes."""
from collections import Counter,defaultdict
from hashlib import sha1,sha256
from pathlib import Path
import csv,io,json,zipfile
R=Path(__file__).resolve().parent
PINS={'excerpts-corpus-3.csv':'831cd144bdc90c45c0fdee4e5ae581f220dc6e46','cleaned-corpus-3.zip':'3b37d281297ddf1104da6a87b529154d4010cb6b'}
def h(x):return sha256(x).hexdigest()
def get(name):
 b=(R/name).read_bytes()
 if sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=PINS[name]:raise ValueError('blob mismatch')
 return b
def main():
 exraw=get('excerpts-corpus-3.csv');zraw=get('cleaned-corpus-3.zip')
 ex=list(csv.reader(io.StringIO(exraw.decode('utf-8-sig'),newline='')))
 if any(len(x)!=3 for x in ex):raise ValueError('excerpt structure')
 ids={x[0] for x in ex};text_to_ids=defaultdict(list)
 for x in ex:text_to_ids[x[2]].append(x[0])
 flags=Counter();text_matches=Counter();unit_triplets=defaultdict(set);unit_counts=Counter();goldmatch=Counter();idslots=Counter()
 with zipfile.ZipFile(io.BytesIO(zraw)) as z:
  members=z.namelist()
  if len(members)!=1:raise ValueError('archive structure')
  with z.open(members[0]) as f:
   for row in csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')):
    if len(row)!=35:raise ValueError('row structure')
    flag=row[2].casefold()
    if flag not in ('true','false'):raise ValueError('unknown golden flag')
    flags[flag]+=1
    matched=sum(row[i] in text_to_ids for i in (31,32,33));text_matches[matched]+=1;goldmatch[(flag,matched)]+=1
    for i in (22,23,24):idslots['match' if row[i] in ids else 'unmatched']+=1
    if flag=='false' and matched==3:
     trip=tuple(h(row[i].encode('utf-8')) for i in (31,32,33))
     unit_triplets[row[0]].add(trip);unit_counts[row[0]]+=1
 out={'policy':'literary_style_corpus3_text_join_v2','excerpt_sha256':h(exraw),'cleaned_sha256':h(zraw),
  'excerpt_rows':len(ex),'unique_excerpt_ids':len(ids),'unique_excerpt_texts':len(text_to_ids),
  'duplicate_text_groups':sum(len(v)>1 for v in text_to_ids.values()),
  'excerpt_texts_with_replacement_character':sum('\ufffd' in x[2] for x in ex),
  'row_counts_by_golden_flag':dict(sorted(flags.items())),'matches_per_row':dict(sorted(text_matches.items())),
  'golden_by_match_count':{'%s_%d'%k:v for k,v in sorted(goldmatch.items())},
  'documented_id_slot_matches':dict(idslots),'non_golden_text_joined_unit_count':len(unit_triplets),
  'units_with_multiple_ordered_triplets':sum(len(v)>1 for v in unit_triplets.values()),
  'unit_row_count_distribution':dict(sorted(Counter(unit_counts.values()).items())),
  'limits':['All CSV rows, including individual choices, comments, demographic fields and excerpt text, were decoded in process; only structural aggregates are retained here.',
   'The initial inspection inadvertently printed the first rows, including excerpt text and a comparison record; this is prior exposure.',
   'Flags and column positions follow released source, not independent validation of historic UI or dataset cleaning.',
   'An exact text match supports repository-internal linkage, not author/source rights or provenance authenticity.',
   'Multiple rows can share a unit, worker, excerpt or book and are not independent human samples.']}
 raw=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
 with (R/'corpus3-text-join-v2.json').open('xb') as f:f.write(raw)
 print(json.dumps({'sha256':h(raw),**out},sort_keys=True))
if __name__=='__main__':main()
