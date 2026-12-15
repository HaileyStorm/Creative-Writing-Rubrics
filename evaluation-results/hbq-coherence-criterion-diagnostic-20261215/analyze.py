"""Post-hoc leave-one-criterion-out analysis of frozen CoheSentia scores."""
import argparse, hashlib, json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

PINS={'predictions-v1.private.json':'4ebd9c4b3eed0b2a8e71425caf0e00614314c68d1ea70a39edf62048e8ae47e6',
      'references-v1.private.json':'81b55120a400ad64035c8c8507bf92780b6366a4c36d693243aa2d9343239652',
      'prepared-v1/plan.json':'f4dc18b91bd2d416c4af6737735495f2ecbe221b3bc2f010b03694493e4a3c47'}
sha=lambda x:hashlib.sha256(x).hexdigest()
def read(path,pin):
    raw=path.read_bytes()
    if sha(raw)!=pin:raise ValueError('Changed source: '+str(path))
    return json.loads(raw)
def sign(x):return (x>0)-(x<0)
def compare(rows,key,reference,ceiling=False):
    counts=Counter()
    for left,right in combinations(rows,2):
        if ceiling and (left['canonical']!=100 or right['canonical']!=100):continue
        target=sign(left[reference]-right[reference])
        if not target:counts['reference_tie']+=1;continue
        a,b=left[key],right[key]
        if a is None or b is None:counts['unavailable']+=1;continue
        observed=sign(a-b)
        counts['tie' if observed==0 else 'correct' if observed==target else 'opposite']+=1
    n=counts['correct']+counts['tie']+counts['opposite']
    return {'correct':counts['correct'],'tie':counts['tie'],'opposite':counts['opposite'],
            'reference_tie':counts['reference_tie'],'unavailable':counts['unavailable'],
            'strict_pairs':n,'credit':float(Fraction(2*counts['correct']+counts['tie'],2*n)) if n else None}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--source',required=True,type=Path);parser.add_argument('--output',required=True,type=Path);args=parser.parse_args()
    source=args.source.resolve(); predictions,refs,plan=(read(source/name,pin) for name,pin in PINS.items())
    if predictions['plan_sha256']!=PINS['prepared-v1/plan.json'] or refs['prediction_sha256']!=PINS['predictions-v1.private.json']:raise ValueError('Freeze binding differs')
    rows=[];question_ids=None;state_counts={}
    for index,(p,h,z) in enumerate(zip(predictions['rows'],refs['rows'],plan['cases'],strict=True),1):
        if any(x['ordinal']!=index for x in (p,h,z)) or p['sourceKey']!=h['sourceKey'] or h['sourceKey']!=z['sourceKey'] or p['storyID']!=h['storyID'] or h['storyID']!=z['storyID']:raise ValueError('Case identity mismatch')
        if any(h[k]['state']!='accepted' for k in ('holistic','incremental')):raise ValueError('Reference not admitted')
        score=read(source/f'live-cohesentia-v1/case-{index:03d}/cwr/score.json',p['cwr']['score_sha256'])
        if score['status']!='SCORED' or score['hard_gate_status']!='VALID' or len(score['domains'])!=1:raise ValueError('Invalid score')
        questions=score['domains'][0]['questions'];ids=tuple(q['question_id'] for q in questions)
        if len(ids)!=7 or len(set(ids))!=7 or (question_ids is not None and ids!=question_ids):raise ValueError('Question bank mismatch')
        question_ids=ids
        components={};weights={}
        for q in questions:
            qid=q['question_id'];state=q['verdict'];state_counts.setdefault(qid,Counter())[state]+=1
            if state in ('NOT_APPLICABLE','CANNOT_ASSESS'):components[qid]=None;continue
            if state not in ('YES','NO') or type(q['confidence']) not in (int,float):raise ValueError('Invalid state')
            conf=Fraction(str(q['confidence']));weight=Fraction(str(q['weight']))
            if not 0<=conf<=1 or weight<=0:raise ValueError('Invalid confidence or weight')
            components[qid]=conf if state=='YES' else 1-conf;weights[qid]=weight
        def projected(excluded=None):
            keep=[q for q in ids if q!=excluded and components[q] is not None]
            return sum((components[q]*weights[q] for q in keep),Fraction())/sum((weights[q] for q in keep),Fraction()) if keep else None
        full=projected()
        if full!=Fraction(p['cwr']['confidence_projection']) or Fraction(str(score['final_score']['observed']))!=Fraction(str(p['cwr']['canonical'])):raise ValueError('Frozen score mismatch')
        row={'canonical':Fraction(str(p['cwr']['canonical'])),'full':full,'direct':Fraction(p['direct']),
             'words':p['words'],'holistic':h['holistic']['consensus'],'incremental':h['incremental']['consensus']}
        for q in ids:row['without:'+q]=projected(q);row['only:'+q]=components[q]
        rows.append(row)
    if len(rows)!=49:raise ValueError('Unexpected cohort')
    metrics={}
    for target in ('holistic','incremental'):
        metrics[target]={}
        for group,ceiling in [('all',False),('canonical_ceiling_subset',True)]:
            metrics[target][group]={key:compare(rows,key,target,ceiling) for key in ['canonical','full','direct','words']+['without:'+x for x in question_ids]+['only:'+x for x in question_ids]}
    prior=metrics['holistic']['all']
    if (prior['canonical']['strict_pairs'],prior['canonical']['correct'],prior['canonical']['tie'],prior['full']['correct'],prior['direct']['correct'])!=(815,649,93,735,740):raise ValueError('Published primary partition differs')
    result={'policy':'cohesentia_criterion_diagnostic_v1','source_sha256':PINS,'analysis_sha256':sha(Path(__file__).read_bytes()),
            'cases':len(rows),'question_states':{k:dict(v) for k,v in state_counts.items()},'comparisons':metrics,
            'limits':'Post-hoc conditional analysis of previously opened labels and saved outputs. Seven correlated ablations and isolated criteria are not independently selected tests, causal effects, calibrated probabilities, or evidence for promotion. Pairs share stories and raters; no correction for multiplicity is applied.'}
    args.output.mkdir(exist_ok=False)
    data=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with (args.output/'aggregate.json').open('xb') as f:f.write(data)
    print(json.dumps({'aggregate_sha256':sha(data),'holistic':metrics['holistic']['all'],'states':result['question_states']}))
if __name__=='__main__':main()
