"""Descriptive anchor-resampling sensitivity for the fixed style baseline."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import csv,io,json,random,zipfile
R=Path(__file__).resolve().parent
def h(b):return sha256(b).hexdigest()
def pin(path,expected):
 raw=path.read_bytes()
 if h(raw)!=expected:raise ValueError('source mismatch: '+path.name)
 return raw

def main():
 script=R/'corpus3_char_trigram_baseline_v1.py'
 source=script.read_bytes().replace(b'\r\n',b'\n')
 if h(source)!='3f422ce4cd293e8f5c28276e37c459bde59c1be2d769db78c30baacf758f2863':raise ValueError('source mismatch: '+script.name)
 m={'__file__':str(script),'__name__':'_pinned_baseline'}
 exec(compile(source,str(script),'exec'),m)
 base=json.loads(pin(R/'corpus3-char-trigram-baseline-v1.json','5c5faef334a5c6da69773f2fccd500151682971ee02a279b4e81f744967824a7'))
 human=json.loads(pin(R/'corpus3-reader-agreement-v1.json','814e06162118990e86539006a5e1b2573a46136cfd50bdbb61aaab79110a8e38'))
 eraw=m['get']('excerpts-corpus-3.csv');zraw=m['get']('cleaned-corpus-3.zip')
 texts={x[2] for x in csv.reader(io.StringIO(eraw.decode('utf-8-sig'),newline=''))}
 if len(texts)!=56:raise ValueError('excerpt scope')
 vectors={x:m['vector'](x) for x in texts};units=defaultdict(list);trips={};marginal=Counter()
 with zipfile.ZipFile(io.BytesIO(zraw)) as z,z.open(z.namelist()[0]) as f:
  for row in csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')):
   if len(row)!=35 or row[2].casefold() not in ('true','false'):raise ValueError('row shape')
   if row[2].casefold()=='true':continue
   trip=tuple(row[i] for i in (31,32,33));choice=row[19].strip()
   if any(t not in vectors for t in trip) or choice not in ('2','3'):raise ValueError('row content')
   if row[0] in trips and trips[row[0]]!=trip:raise ValueError('unit mismatch')
   trips[row[0]]=trip;units[row[0]].append(choice);marginal[choice]+=1
 if len(units)!=1680 or sum(marginal.values())!=11090:raise ValueError('scope')
 anchors=defaultdict(lambda:[0,0,0,0,0])
 for uid,choices in units.items():
  a,b,c=trips[uid];ab=m['cosine'](vectors[a],vectors[b]);ac=m['cosine'](vectors[a],vectors[c])
  pred='2' if ab>ac else '3' if ac>ab else 'tie'
  k=anchors[h(a.encode())];k[0]+=1;k[1]+=sum(.5 if pred=='tie' else int(v==pred) for v in choices);k[2]+=len(choices)
  cc=Counter(choices);k[3]+=sum(n*(n-1)//2 for n in cc.values());k[4]+=len(choices)*(len(choices)-1)//2
 if len(anchors)!=56 or any(x[0]!=30 for x in anchors.values()):raise ValueError('anchor scope')
 seq=[anchors[k] for k in sorted(anchors)];obs_base=sum(x[1] for x in seq)/sum(x[2] for x in seq);obs_human=sum(x[3] for x in seq)/sum(x[4] for x in seq)
 if abs(obs_base-base['pooled_vote_credit'])>1e-12 or abs(obs_human-human['pooled_pair_agreement'])>1e-12:raise ValueError('baseline parity')
 n=sum(marginal.values()); expected=sum((v/n)**2 for v in marginal.values());kappa=(obs_human-expected)/(1-expected) if expected<1 else None
 rng=random.Random(20261210);samples_base=[];samples_human=[]
 for _ in range(10000):
  sample=[seq[rng.randrange(len(seq))] for _ in seq]
  samples_base.append(sum(x[1] for x in sample)/sum(x[2] for x in sample))
  samples_human.append(sum(x[3] for x in sample)/sum(x[4] for x in sample))
 def interval(xs):
  xs.sort();return [xs[249],xs[9749]]
 out={'policy':'literary_style_anchor_resampling_v2','baseline_sha256':h((R/'corpus3-char-trigram-baseline-v1.json').read_bytes()),
  'reader_agreement_sha256':h((R/'corpus3-reader-agreement-v1.json').read_bytes()),'anchors':len(seq),'triplets_per_anchor':30,
  'draws':10000,'seed':20261210,'pooled_category_counts':dict(sorted(marginal.items())),
  'observed_reader_pair_agreement':obs_human,'pooled_marginal_chance_agreement':expected,
  'pooled_marginal_adjusted_pair_agreement':kappa,
  'observed_baseline_vote_agreement':obs_base,'anchor_resampling_empirical_2_5_to_97_5':{'baseline_vote_agreement':interval(samples_base),'reader_pair_agreement':interval(samples_human)},
  'limits':['Post-hoc descriptive sensitivity, not a confidence interval or inferential guarantee: anchors are a selected finite set.',
   'Resampling anchors retains within-anchor triplets but does not model candidate-excerpt reuse, repeated workers, books, filtering or population sampling.',
   'Pooled marginal adjustment uses two position-coded categories and is not a calibrated chance model, accuracy, human ceiling or a population reliability estimate.',
   'Reader-pair and baseline-vote statistics use different pair/row denominators and must not be compared as equal estimands.',
   'No CWR score, new model call, human label, individual outcome, text or worker identity is published.']}
 raw=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode()
 with (R/'corpus3-anchor-sensitivity-v2.json').open('xb') as f:f.write(raw)
 print(json.dumps({'sha256':h(raw),**out},sort_keys=True))
if __name__=='__main__':main()
