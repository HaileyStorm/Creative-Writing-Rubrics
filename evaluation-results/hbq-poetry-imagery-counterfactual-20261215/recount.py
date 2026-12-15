"""Independent matched-pair count; emits only aggregate counts."""
import argparse,hashlib,json,sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('--study-root',type=Path,required=True)
parser.add_argument('--prior-study-root',type=Path,required=True)
args=parser.parse_args();R=args.study_root;S=args.prior_study_root
def load(p,pin):
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Input hash mismatch')
    return json.loads(raw)
new=load(R/'predictions-v1.private.json','1364c09d71ed3abcf5a619ab460ff277cacad56051ebf277481a58673b6968f9')
old=load(S/'predictions-combined-v1.private.json','4166e29ade216899e7576541422f12d4de1826c1916a1af588989c57da09c4f5')
ref=load(S/'references-combined-v1.private.json','c2551e3f5ad6b1de119f85aa91d4198dbd184ddda5499e7b5cc5decc66f93ff9')
man=load(S/'prepared-v1/manifest.private.json','eb9f5856324f6b896c062c6040b3a9176dc0df2ef54e63a46efac15b549b8d69')
candidate={x['old_case']:x['rating'] for x in new['results']}
references={x['case']:x['mean_exact'] for x in ref['aggregates']}
prior={(x['kind'],x.get('case',x.get('pair')),x.get('orientation')):x for x in old['results']}
counts={k:Counter() for k in ('candidate','cwr','direct','pairwise')};ties=missing=0
for pair in man['pairs']:
    a,b=pair['first_case'],pair['second_case']
    if a not in candidate or b not in candidate:continue
    if None in (candidate[a],candidate[b],references[a],references[b]):missing+=1;continue
    delta=Fraction(references[a])-Fraction(references[b])
    if not delta:ties+=1;continue
    human=1 if delta>0 else -1
    for name,x,y in [('candidate',candidate[a],candidate[b]),('cwr',prior[('cwr',a,None)]['score'],prior[('cwr',b,None)]['score']),('direct',prior[('direct',a,None)]['rating'],prior[('direct',b,None)]['rating'])]:
        diff=Fraction(str(x))-Fraction(str(y));state='tie' if diff==0 else ('agree' if (diff>0)==(human>0) else 'opposed');counts[name][state]+=1
    for orientation in ('ab','ba'):
        value=prior[('pair',pair['pair'],orientation)]['preference'];direction={'A':1,'B':-1,'TIE':0}[value]*(1 if orientation=='ab' else -1)
        counts['pairwise']['tie' if not direction else ('agree' if direction==human else 'opposed')]+=1
dist=Counter(x for x in candidate.values() if x is not None)
result={'matched_strict_pairs':sum(counts['candidate'].values()),'human_ties':ties,'missing_pairs':missing,
        'counts':{k:dict(sorted(v.items())) for k,v in counts.items()},'candidate_distribution':dict(sorted(dist.items())),
        'quote_cases':sum(x['has_quote'] for x in new['results'])}
raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
sys.stdout.buffer.write(raw)
