"""Evaluate the frozen direct-first tie-break using selected consensus labels."""
import argparse,hashlib,json,random
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

R=Path(__file__).resolve().parent;sha=lambda b:hashlib.sha256(b).hexdigest()
PLAN='24bee391a135469e02d480e3bf352ca9183fb5fe59e7d8798501c23e779d35b9'
AMEND='6f45d25fae10a1902a28594b264f90364b58008ddf1db3b5b9847e0066ca85bb'
METHODS=('candidate','direct','direct_then_words','canonical','projection','words')
def read(path,pin):
    b=path.read_bytes()
    if sha(b)!=pin:raise ValueError('Changed input '+str(path))
    return json.loads(b)
def sign(a,b):return (a>b)-(a<b)
def evaluate(pairs,target):
    states=Counter();rows=[]
    for p,r in pairs:
        ref=r[target];states['reference_'+ref['state']]+=1
        if ref['state']!='accepted' or p['direct'] is None or p['cwr']['canonical'] is None or p['cwr']['confidence_projection'] is None:
            states['excluded_case']+=1;continue
        direct=p['direct'];canonical=Fraction(str(p['cwr']['canonical']));projection=Fraction(p['cwr']['confidence_projection']);words=p['words']
        if type(direct) is not int or not 1<=direct<=5 or not 0<=canonical<=100 or not 0<=projection<=1 or type(words) is not int or words<1:raise ValueError('Invalid prediction')
        rows.append({'human':ref['consensus'],'candidate':(direct,projection),'direct':direct,'direct_then_words':(direct,words),
                     'canonical':canonical,'projection':projection,'words':words,'coverage':p['cwr']['coverage']})
    counts={k:Counter() for k in METHODS};tie_break=Counter();strict=[];human_ties=0
    for (i,a),(j,b) in combinations(enumerate(rows),2):
        human=sign(a['human'],b['human'])
        if not human:human_ties+=1;continue
        values={}
        for k in METHODS:
            rank=sign(a[k],b[k]);state='tie' if not rank else 'correct' if rank==human else 'opposite';counts[k][state]+=1
            values[k]=1 if not rank else 2 if rank==human else 0
        if a['direct']==b['direct']:
            diff=sign(a['projection'],b['projection'])
            tie_break['tie' if not diff else 'correct' if diff==human else 'opposite']+=1
        strict.append((i,j,values))
    n=len(strict);result={'planned_cases':32,'common_cases':len(rows),'case_states':dict(states),'strict_pairs':n,'human_ties':human_ties,
                          'direct_tie_break':dict(tie_break),'methods':{},'bootstrap':None}
    for k in METHODS:
        c=counts[k];result['methods'][k]={'correct':c['correct'],'tie':c['tie'],'opposite':c['opposite'],
            'credit':float(Fraction(2*c['correct']+c['tie'],2*n)) if n else None}
    result['scale_counts']={}
    for k,lo,hi in [('direct',Fraction(1),Fraction(5)),('canonical',Fraction(0),Fraction(100)),('projection',Fraction(0),Fraction(1)),('human',Fraction(1),Fraction(5))]:
        values=[Fraction(x[k]) for x in rows];width=hi-lo
        result['scale_counts'][k]={'n':len(values),'floor':sum(x==lo for x in values),'ceiling':sum(x==hi for x in values),
                                  'near_floor':sum(x<=lo+width/10 for x in values),'near_ceiling':sum(x>=hi-width/10 for x in values)}
    result['coverage']={'cwr_min':min((x['coverage'] for x in rows),default=None),'cwr_max':max((x['coverage'] for x in rows),default=None),
                        'direct_assessed':sum(p['direct'] is not None for p,_ in pairs)}
    if n:
        points=lambda k:2*counts[k]['correct']+counts[k]['tie']
        delta={k:Fraction(points('candidate')-points(k),2*n) for k in ('direct','direct_then_words')}
        result['candidate_minus']={k:float(value) for k,value in delta.items()}
        rng=random.Random(20261215);samples={'direct':[],'direct_then_words':[]};size=len(rows)
        for _ in range(10000):
            freq=[0]*size
            for j in range(size):freq[rng.randrange(size)]+=1
            denom=0;diff={'direct':0,'direct_then_words':0}
            for i,j,values in strict:
                weight=freq[i]*freq[j]
                if not weight:continue
                denom+=2*weight
                for k in diff:diff[k]+=(values['candidate']-values[k])*weight
            if denom:
                for k in diff:samples[k].append(diff[k]/denom)
        result['bootstrap']={}
        for k,values in samples.items():
            values.sort();m=len(values)
            result['bootstrap'][k]={'usable':m,'percentile_95':[values[int(.025*(m-1))],values[int(.975*(m-1))]] if m else None}
    if target=='holistic':
        result['screen']='insufficient' if len(rows)<24 or n<100 else ('pass' if delta['direct']>=Fraction(2,100) and delta['direct_then_words']>=0 else 'fail')
    return result
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--prediction-sha256',required=True);ap.add_argument('--reference-sha256',required=True);a=ap.parse_args()
    pred=read(R/'predictions-v1.private.json',a.prediction_sha256);refs=read(R/'references-v1.private.json',a.reference_sha256)
    if pred.get('plan_sha256')!=PLAN or pred.get('native_receipts_replayed')!=64 or refs.get('plan_sha256')!=PLAN or refs.get('prediction_sha256')!=a.prediction_sha256 or len(pred['cases'])!=32 or len(refs['cases'])!=32:raise ValueError('Freeze mismatch')
    if sha((R/'AMENDMENT-v1.md').read_bytes())!=AMEND:raise ValueError('Amendment changed')
    pairs=[]
    for i,(p,r) in enumerate(zip(pred['cases'],refs['cases'],strict=True),1):
        if p['ordinal']!=i or r['ordinal']!=i or p['sourceKey']!=r['sourceKey'] or p['storyID']!=r['storyID']:raise ValueError('Identity mismatch')
        pairs.append((p,r))
    result={'policy':'cohesentia_direct_tiebreak_analysis_v1','prediction_sha256':a.prediction_sha256,'reference_sha256':a.reference_sha256,
            'plan_sha256':PLAN,'amendment_sha256':AMEND,'holistic':evaluate(pairs,'holistic'),'incremental':evaluate(pairs,'incremental'),
            'limits':'Same-source, possibly shared raters; post-hoc candidate selection; human scores and model outputs may have historical/pretraining exposure. Bootstrap resamples stories conditionally, not readers. No promotion follows.'}
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with (R/'analysis-v1.json').open('xb') as f:f.write(raw)
    print(json.dumps({'sha256':sha(raw),'holistic':result['holistic'],'incremental':result['incremental']}))
if __name__=='__main__':main()
