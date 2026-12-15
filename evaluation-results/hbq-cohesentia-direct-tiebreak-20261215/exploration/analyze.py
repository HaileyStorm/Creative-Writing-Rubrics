"""Exploratory direct-first tie-breakers on already opened saved cohorts."""
import hashlib,json
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

HERE=Path(__file__).resolve().parent;V=HERE.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(path,pin):
    raw=path.read_bytes()
    if sha(raw)!=pin:raise ValueError('Changed input '+str(path))
    return json.loads(raw)
def sign(x):return (x>0)-(x<0)
def score_parts(score, saved):
    if score['status']!='SCORED' or score['hard_gate_status']!='VALID' or len(score['domains'])!=1:raise ValueError('Invalid score')
    q=score['domains'][0]['questions']; ids=[x['question_id'] for x in q]
    if len(q)!=7 or len(set(ids))!=7:raise ValueError('Unexpected criterion bank')
    n=d=Fraction();local=None
    for x in q:
        state=x['verdict']
        if state in ('NOT_APPLICABLE','CANNOT_ASSESS'):continue
        if state not in ('YES','NO') or type(x['confidence']) not in (int,float):raise ValueError('Invalid judgment')
        c=Fraction(str(x['confidence']));w=Fraction(str(x['weight']))
        if not 0<=c<=1 or w<=0:raise ValueError('Invalid confidence or weight')
        value=c if state=='YES' else 1-c;n+=value*w;d+=w
        if x['question_id'].endswith('.local_sequence'):local=value
    if not d or n/d!=Fraction(saved):raise ValueError('Projection mismatch')
    return n/d,local
def metrics(groups):
    counts={name:Counter() for name in ('direct','full','local','direct_then_full','direct_then_local')}
    context_credits={name:[] for name in counts}; reference_ties=0; direct_tied=Counter();cases=0
    for group in groups:
        localcounts={name:Counter() for name in counts};cases+=len(group)
        for a,b in combinations(group,2):
            h=sign(a['human']-b['human'])
            if not h:reference_ties+=1;continue
            diff={key:None if a[key] is None or b[key] is None else sign(a[key]-b[key]) for key in ('direct','full','local')}
            for name,base in [('direct_then_full','full'),('direct_then_local','local')]:
                diff[name]=diff['direct'] if diff['direct'] else diff[base]
            if diff['direct']==0:
                for k in ('full','local'):
                    d=diff[k];direct_tied[k+('_missing' if d is None else '_tie' if not d else '_correct' if d==h else '_opposite')]+=1
            for name,d in diff.items():
                localcounts[name]['missing' if d is None else 'tie' if d==0 else 'correct' if d==h else 'opposite']+=1
        for name,c in localcounts.items():
            counts[name].update(c);n=c['correct']+c['tie']+c['opposite']
            if n:context_credits[name].append(Fraction(2*c['correct']+c['tie'],2*n))
    out={}
    for name,c in counts.items():
        n=c['correct']+c['tie']+c['opposite']
        out[name]={'correct':c['correct'],'tie':c['tie'],'opposite':c['opposite'],'missing':c['missing'],
                   'strict_pairs':n,'pooled_credit':float(Fraction(2*c['correct']+c['tie'],2*n)) if n else None,
                   'equal_context_credit':float(sum(context_credits[name],Fraction())/len(context_credits[name])) if context_credits[name] else None,
                   'eligible_contexts':len(context_credits[name])}
    return {'cases':cases,'contexts':len(groups),'reference_ties':reference_ties,'direct_tied_partition':dict(direct_tied),'methods':out}
def main():
    results={}
    specs=[('cohesentia','cohesentia-reserve-20261215','live-cohesentia-v1','4ebd9c4b3eed0b2a8e71425caf0e00614314c68d1ea70a39edf62048e8ae47e6','81b55120a400ad64035c8c8507bf92780b6366a4c36d693243aa2d9343239652'),
           ('plotguided','plotguided-confirmation-20261215','live-plotguided-v1','9ef1bf259c831ca399a4ac474e32d58fa6b1192898f635ee120a85bfc106e173','ef01d35f253c852268e8360b15c2606a77f45cef095c841ebfcdff0666598591')]
    for name,directory,live,pin,refpin in specs:
        s=V/directory;p=load(s/'predictions-v1.private.json',pin);r=load(s/'references-v1.private.json',refpin)
        if r['prediction_sha256']!=pin:raise ValueError('Freeze mismatch')
        rows=[]
        for i,(x,y) in enumerate(zip(p['rows'],r['rows'],strict=True),1):
            if x['ordinal']!=i or y['ordinal']!=i or x['sourceKey']!=y['sourceKey']:raise ValueError('Identity mismatch')
            score=load(s/f'{live}/case-{i:03d}/cwr/score.json',x['cwr']['score_sha256'])
            full,local=score_parts(score,x['cwr']['confidence_projection'])
            human=Fraction(y['holistic']['consensus']) if name=='cohesentia' else Fraction(y['human_mean'])
            rows.append({'human':human,'direct':Fraction(str(x['direct'])),'full':full,'local':local})
        if len(rows)!=(49 if name=='cohesentia' else 40):raise ValueError('Unexpected sample')
        results[name]=metrics([rows])
    s=V/'nextchapter-coherence-20261214';ppin='a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da'
    p=load(s/'predictions-v1.private.json',ppin);r=load(s/'references-released_scalar_coherence_v1.private.json','779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67')
    if r['prediction_freeze_sha256']!=ppin:raise ValueError('Freeze mismatch')
    groups=defaultdict(list)
    for i,(x,y) in enumerate(zip(p['cases'],r['cases'],strict=True),1):
        if x['ordinal']!=i or any(x[k]!=y[k] for k in ('ordinal','population','context_ordinal','case_id','condition_sha256','story_sha256')) or y['state']!='accepted':raise ValueError('Identity mismatch')
        if x['canonical'] is None or x['confidence_projection'] is None or x['direct'] is None:continue
        score=load(s/f'live-nextchapter-coherence-v1/case-{i:03d}/cwr/score.json',x['score_sha256'])
        full,local=score_parts(score,x['confidence_projection'])
        groups[(x['population'],x['context_ordinal'])].append({'human':Fraction(y['target']),'direct':Fraction(str(x['direct'])),'full':full,'local':local})
    for pop in ('crowdsource','inhouse'):
        chosen=[v for (p,_),v in sorted(groups.items()) if p==pop]
        if len(chosen)!=12:raise ValueError('Contexts differ')
        results['nextchapter_'+pop]=metrics(chosen)
    if results['cohesentia']['methods']['direct']['strict_pairs']!=815 or results['plotguided']['methods']['direct']['strict_pairs']!=718 or results['nextchapter_crowdsource']['methods']['direct']['strict_pairs']!=61:raise ValueError('Published denominator differs')
    output={'policy':'direct_first_coherence_hybrid_exploration_v1','results':results,
            'limits':'Post-hoc selection on opened references; hybrid combines two separately elicited outputs, does not correct direct strict-order errors, and pair observations are dependent. Next Chapter weights contexts equally. No calibrated probabilities, causal claim, independent confirmation or rubric promotion.'}
    raw=(json.dumps(output,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with (HERE/'aggregate-v1.json').open('xb') as f:f.write(raw)
    print(json.dumps({'sha256':sha(raw),'results':results}))
if __name__=='__main__':main()
