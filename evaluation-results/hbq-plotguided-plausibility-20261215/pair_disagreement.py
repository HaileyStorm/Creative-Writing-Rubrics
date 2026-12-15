"""Explain the published Plot-guided pair-credit comparison from retained inputs."""
import argparse, hashlib, json
from collections import Counter
from fractions import Fraction
from pathlib import Path
PRED='9ef1bf259c831ca399a4ac474e32d58fa6b1192898f635ee120a85bfc106e173'
REF='ef01d35f253c852268e8360b15c2606a77f45cef095c841ebfcdff0666598591'
PLAN='8a2b350a10019b8dc227ca5aa5694b85bfc506b846cd1210ca75c8b5f896c5b5'
def read(p,expected):
    b=p.read_bytes()
    if hashlib.sha256(b).hexdigest()!=expected:raise ValueError('Changed input: '+p.name)
    return json.loads(b)
def sign(x):return (x>0)-(x<0)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--study-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    p=read(a.study_root/'predictions-v1.private.json',PRED);r=read(a.study_root/'references-v1.private.json',REF)
    if p['plan_sha256']!=PLAN or r['plan_sha256']!=PLAN or r['prediction_sha256']!=PRED or len(p['rows'])!=40 or len(r['rows'])!=40:
        raise ValueError('Frozen inputs do not match')
    rows=[]
    for n,(x,y) in enumerate(zip(p['rows'],r['rows'],strict=True),1):
        if x['ordinal']!=n or y['ordinal']!=n or x['sourceKey']!=y['sourceKey']:raise ValueError('Identity mismatch')
        c=x['cwr']
        if any(z is None for z in (c['canonical'],c['confidence_projection'],x['direct'],y['human_mean'])):raise ValueError('Incomplete prediction')
        rows.append({'human':Fraction(y['human_mean']),'canonical':Fraction(str(c['canonical'])),
                     'projection':Fraction(c['confidence_projection']),'direct':Fraction(x['direct'])})
    matrix=Counter();canonical_matrix=Counter();buckets={};human_ties=0
    for i,x in enumerate(rows):
        for y in rows[i+1:]:
            h=sign(x['human']-y['human'])
            if not h:human_ties+=1;continue
            outcome={}
            for m in ('canonical','projection','direct'):
                d=sign(x[m]-y[m])
                outcome[m]='tie' if not d else 'correct' if d==h else 'opposite'
            matrix[(outcome['direct'],outcome['projection'])]+=1
            canonical_matrix[(outcome['canonical'],outcome['projection'])]+=1
            for label,key in [('direct_'+outcome['direct'],'direct'),('canonical_'+outcome['canonical'],'canonical')]:
                bucket=buckets.setdefault(label,{'pairs':0,'projection_correct':0,'projection_tie':0,'projection_opposite':0,
                                                'projection_minus_baseline_half_credits':0})
                bucket['pairs']+=1;bucket['projection_'+outcome['projection']]+=1
                credit={'correct':2,'tie':1,'opposite':0}
                bucket['projection_minus_baseline_half_credits']+=credit[outcome['projection']]-credit[outcome[key]]
    def table(c):return {a:{b:c[(a,b)] for b in ('correct','tie','opposite')} for a in ('correct','tie','opposite')}
    if human_ties!=62 or sum(matrix.values())!=718 or sum(canonical_matrix.values())!=718:raise ValueError('Published pair coverage differs')
    if [sum(matrix[(d,p)] for d in ('correct','tie','opposite')) for p in ('correct','tie','opposite')]!=[563,33,122]:raise ValueError('Projection partition differs')
    if [sum(matrix[(d,p)] for p in ('correct','tie','opposite')) for d in ('correct','tie','opposite')]!=[439,255,24]:raise ValueError('Direct partition differs')
    out={'policy':'plotguided_pair_disagreement_v1','prediction_sha256':PRED,'reference_sha256':REF,
         'matched_cases':40,'human_mean_ties':human_ties,'strict_reference_pairs':718,
         'direct_by_projection':table(matrix),'canonical_by_projection':table(canonical_matrix),'buckets':buckets,
         'limits':['Post-hoc descriptive analysis of fixed exposed outcomes; source model, prompts and scales differ.',
                   'Pairs share stories and readers and are not independent.',
                   'These are orderings derived from reader means, not direct human pairwise judgments.']}
    data=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
    with a.output.open('xb') as f:f.write(data)
    print(json.dumps({'sha256':hashlib.sha256(data).hexdigest(),'result':out},sort_keys=True))
if __name__=='__main__':main()
