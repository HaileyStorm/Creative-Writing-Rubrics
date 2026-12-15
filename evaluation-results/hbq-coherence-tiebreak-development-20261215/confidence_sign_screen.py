"""Post-hoc sign-preserving confidence comparison on four retained panels."""
import argparse, hashlib, importlib.util, json, statistics
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

SOURCE_SHA='1b1ee1f7a338e174dfda3d7efc446ea2959991d32b049fd12b8eccf4f969c03c'

def pair_credit(rows, key):
    n=correct=ties=0
    for a,b in combinations(rows,2):
        h=(a['human']>b['human'])-(a['human']<b['human'])
        if not h: continue
        x=(a[key]>b[key])-(a[key]<b[key]); n+=1; correct+=x==h; ties+=x==0
    return {'cases':len(rows),'strict_pairs':n,'ties':ties,'credit':(correct+ties/2)/n if n else None}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evaluation-root',type=Path,required=True)
    ap.add_argument('--visual-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    path=args.evaluation_root/'hbq-coherence-tiebreak-development-20261215'/'analyze.py'
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SOURCE_SHA: raise ValueError('Existing loader differs')
    spec=importlib.util.spec_from_file_location('prior',path); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.V=args.visual_root
    old=m.local_and_full; counts=Counter()
    def candidate(score,expected):
        local,_=old(score,expected); numerator=denominator=Fraction()
        for q in score['domains'][0]['questions']:
            state=q['verdict']
            if state not in ('YES','NO'): continue
            c,w=Fraction(str(q['confidence'])),Fraction(str(q['weight']))
            counts['assessed']+=1;counts['no']+=state=='NO';counts['below_half']+=c<Fraction(1,2);counts['equal_half']+=c==Fraction(1,2)
            numerator+=w*((1+c)/2 if state=='YES' else (1-c)/2);denominator+=w
        return local,numerator/denominator
    result={}
    for name,fn in [('cohesentia',lambda:m.cohort('cohesentia')),('cohesentia_followup',m.followup),('plotguided',lambda:m.cohort('plotguided'))]:
        m.local_and_full=old; before=fn();m.local_and_full=candidate;after=fn()
        if any(a['human']!=b['human'] or a['direct']!=b['direct'] for a,b in zip(before,after,strict=True)):raise ValueError('Reference or prediction binding changed')
        result[name]={'existing':pair_credit(before,'full'),'sign_preserving':pair_credit(after,'full'),'direct':pair_credit(before,'direct')}
    for variant in ('existing','sign_preserving'):
        m.local_and_full=old if variant=='existing' else candidate
        score=m.score_group;seen=[]
        def collect(rows):
            seen.append(pair_credit(rows,'full'));return score(rows)
        m.score_group=collect;m.nextchapter();m.score_group=score
        if len(seen)!=24:raise ValueError('Context count differs')
        result.setdefault('nextchapter',{})[variant]={name:{'contexts':len(group),'cases':sum(x['cases'] for x in group),
             'strict_pairs':sum(x['strict_pairs'] for x in group),'equal_context_credit':statistics.mean(x['credit'] for x in group if x['credit'] is not None)}
             for name,group in (('crowd',seen[:12]),('inhouse',seen[12:]))}
    if counts['assessed']!=1366 or counts['below_half'] or counts['equal_half']:raise ValueError('Confidence census differs')
    result.update({'policy':'sign_preserving_confidence_development_v1','assessed_confidence_census':dict(counts),
      'formula':'YES: (1+c)/2; NO: (1-c)/2; original weights; unassessed excluded.',
      'limits':'Post-hoc on previously exposed references, not an independent test or calibrated probability. The Next Chapter summary weights contexts equally; shared cases and readers make pairs dependent.'})
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with args.output.open('xb') as f:f.write(raw)
    print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'panels':result},sort_keys=True))
if __name__=='__main__':main()
