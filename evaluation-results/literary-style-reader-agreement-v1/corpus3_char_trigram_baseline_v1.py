"""Fixed, non-trained character-trigram baseline for style-similarity judgments."""
from collections import Counter,defaultdict
from hashlib import sha1,sha256
from math import sqrt
from pathlib import Path
import csv,io,json,zipfile
R=Path(__file__).resolve().parent
BLOBS={'excerpts-corpus-3.csv':'831cd144bdc90c45c0fdee4e5ae581f220dc6e46','cleaned-corpus-3.zip':'3b37d281297ddf1104da6a87b529154d4010cb6b'}
def h(b):return sha256(b).hexdigest()
def get(name):
 b=(R/name).read_bytes()
 if sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=BLOBS[name]:raise ValueError('source mismatch')
 return b
def vector(text):
 s=' '.join(text.casefold().split())
 return Counter(s[i:i+3] for i in range(len(s)-2))
def cosine(a,b):
 dot=sum(n*b.get(k,0) for k,n in a.items())
 aa=sum(n*n for n in a.values());bb=sum(n*n for n in b.values())
 if not aa or not bb:raise ValueError('empty vector')
 return dot/sqrt(aa*bb)
def main():
 prior=(R/'corpus3-reader-agreement-v1.json').read_bytes()
 if h(prior)!='814e06162118990e86539006a5e1b2573a46136cfd50bdbb61aaab79110a8e38':raise ValueError('reference mismatch')
 eraw=get('excerpts-corpus-3.csv');zraw=get('cleaned-corpus-3.zip')
 texts={x[2] for x in csv.reader(io.StringIO(eraw.decode('utf-8-sig'),newline=''))}
 if len(texts)!=56:raise ValueError('excerpt mismatch')
 vectors={x:vector(x) for x in texts};units=defaultdict(list);triplets={}
 with zipfile.ZipFile(io.BytesIO(zraw)) as z,z.open(z.namelist()[0]) as f:
  for row in csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')):
   if len(row)!=35 or row[2].casefold() not in ('true','false'):raise ValueError('row shape/flag')
   if row[2].casefold()=='true':continue
   tri=tuple(row[i] for i in (31,32,33))
   if any(t not in vectors for t in tri):raise ValueError('unmatched excerpt')
   if row[0] in triplets and triplets[row[0]]!=tri:raise ValueError('unit conflict')
   triplets[row[0]]=tri;choice=row[19].strip()
   if choice not in ('2','3'):raise ValueError('unsupported choice')
   units[row[0]].append(choice)
 if len(units)!=1680 or sum(map(len,units.values()))!=11090:raise ValueError('scope mismatch')
 votes=Counter();majority=Counter();unit_credit=[];prediction_counts=Counter()
 for uid,choices in units.items():
  a,b,c=(vectors[x] for x in triplets[uid]);ab=cosine(a,b);ac=cosine(a,c)
  pred='2' if ab>ac else '3' if ac>ab else 'tie';prediction_counts[pred]+=1
  unit_credit.append(sum((.5 if pred=='tie' else int(x==pred)) for x in choices)/len(choices))
  for choice in choices:votes['tie' if pred=='tie' else 'agree' if choice==pred else 'disagree']+=1
  counts=Counter(choices)
  if counts['2']==counts['3']:majority['human_tie']+=1;continue
  if pred=='tie':majority['baseline_tie']+=1
  elif pred==('2' if counts['2']>counts['3'] else '3'):majority['agree']+=1
  else:majority['disagree']+=1
 n=votes['agree']+votes['disagree']+votes['tie']
 m=majority['agree']+majority['disagree']+majority['baseline_tie']
 out={'policy':'literary_style_char_trigram_baseline_v1','source_reader_agreement_sha256':h(prior),
  'excerpt_sha256':h(eraw),'cleaned_archive_sha256':h(zraw),'non_golden_rows':n,'triplets':len(units),
  'method':'Casefold and collapse whitespace; count overlapping character trigrams including spaces, compare cosine similarities A-B versus A-C; higher wins; exact ties get half credit.',
  'prediction_counts':dict(sorted(prediction_counts.items())),'vote_agreement_counts':dict(sorted(votes.items())),
  'pooled_vote_credit':(votes['agree']+.5*votes['tie'])/n,'equal_triplet_vote_credit':sum(unit_credit)/len(unit_credit),
  'human_majority_comparison':{'human_tied_triplets':majority['human_tie'],'baseline_tied_triplets':majority['baseline_tie'],
   'agrees':majority['agree'],'disagrees':majority['disagree'],'comparable_triplets':m,
   'credit_half_for_baseline_ties':(majority['agree']+.5*majority['baseline_tie'])/m if m else None},
  'limits':['Exploratory fixed baseline on previously exposed data; no training, tuning or claim of independent confirmation.',
   'Character overlap can reflect subject matter and names as well as style; it is not the original paper\'s trained model.',
   'Workers, excerpts, books and triplets recur; pooled votes and equal-triplet scores are dependent and include chance agreement.',
   'Style similarity is not quality, author authenticity, revision utility or CWR performance.',
   'Individual choices, texts, worker identities and notes are not projected.']}
 raw=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode()
 with (R/'corpus3-char-trigram-baseline-v1.json').open('xb') as f:f.write(raw)
 print(json.dumps({'sha256':h(raw),**out},sort_keys=True))
if __name__=='__main__':main()
