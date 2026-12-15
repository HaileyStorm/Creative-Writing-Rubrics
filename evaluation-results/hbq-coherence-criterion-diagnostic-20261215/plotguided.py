"""Apply the same exploratory criterion removal to a second exposed source."""
import hashlib,json,runpy
from fractions import Fraction
from pathlib import Path
here=Path(__file__).resolve().parent;source=here.parent/'plotguided-confirmation-20261215'
sha=lambda x:hashlib.sha256(x).hexdigest()
def load(path,pin):
    raw=path.read_bytes()
    if sha(raw)!=pin:raise ValueError('Input changed')
    return json.loads(raw)
helper=runpy.run_path(str(here/'analyze.py'))
p=load(source/'predictions-v1.private.json','9ef1bf259c831ca399a4ac474e32d58fa6b1192898f635ee120a85bfc106e173')
r=load(source/'references-v1.private.json','ef01d35f253c852268e8360b15c2606a77f45cef095c841ebfcdff0666598591')
if r['prediction_sha256']!='9ef1bf259c831ca399a4ac474e32d58fa6b1192898f635ee120a85bfc106e173' or r['plan_sha256']!=p['plan_sha256']:raise ValueError('Freeze mismatch')
rows=[];ids=None;states={}
for i,(x,y) in enumerate(zip(p['rows'],r['rows'],strict=True),1):
    if x['ordinal']!=i or y['ordinal']!=i or x['sourceKey']!=y['sourceKey'] or y['human_rating_count']!=5 or y['distinct_rater_count']!=5:raise ValueError('Case mismatch')
    score=load(source/f'live-plotguided-v1/case-{i:03d}/cwr/score.json',x['cwr']['score_sha256'])
    if score['status']!='SCORED' or score['hard_gate_status']!='VALID' or len(score['domains'])!=1:raise ValueError('Invalid score')
    questions=score['domains'][0]['questions'];here_ids=tuple(q['question_id'] for q in questions)
    if len(here_ids)!=7 or (ids is not None and ids!=here_ids):raise ValueError('Questions differ')
    ids=here_ids;values={};weights={}
    for q in questions:
        k=q['question_id'];state=q['verdict'];states.setdefault(k,{})[state]=states.setdefault(k,{}).get(state,0)+1
        if state in ('NOT_APPLICABLE','CANNOT_ASSESS'):values[k]=None;continue
        if state not in ('YES','NO') or type(q['confidence']) not in (float,int):raise ValueError('Unexpected state')
        c=Fraction(str(q['confidence']));w=Fraction(str(q['weight']))
        if not 0<=c<=1 or w<=0:raise ValueError('Invalid values')
        values[k]=c if state=='YES' else 1-c;weights[k]=w
    def calc(exclude=None):
        use=[k for k in ids if k!=exclude and values[k] is not None]
        return sum((values[k]*weights[k] for k in use),Fraction())/sum((weights[k] for k in use),Fraction()) if use else None
    full=calc()
    if full!=Fraction(x['cwr']['confidence_projection']) or Fraction(str(score['final_score']['observed']))!=Fraction(str(x['cwr']['canonical'])):raise ValueError('Projection differs')
    row={'canonical':Fraction(str(x['cwr']['canonical'])),'full':full,'direct':Fraction(x['direct']),
         'words':x['words'],'human':Fraction(y['human_mean'])}
    for k in ids:row['without:'+k]=calc(k);row['only:'+k]=values[k]
    rows.append(row)
if len(rows)!=40:raise ValueError('Cohort differs')
methods=['canonical','full','direct','words']+['without:'+k for k in ids]+['only:'+k for k in ids]
out={k:helper['compare'](rows,k,'human') for k in methods}
if (out['full']['strict_pairs'],out['full']['correct'],out['full']['tie'],out['canonical']['correct'])!=(718,563,33,301):raise ValueError('Published totals differ')
result={'policy':'plotguided_criterion_diagnostic_v1','prediction_sha256':'9ef1bf259c831ca399a4ac474e32d58fa6b1192898f635ee120a85bfc106e173',
        'reference_sha256':'ef01d35f253c852268e8360b15c2606a77f45cef095c841ebfcdff0666598591','question_states':states,'comparisons':out,
        'limits':'Post-hoc single-source descriptive comparison, not a candidate selection, causal effect, calibration, independent dataset claim, or proof of improvement.'}
data=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
with (here/'result-v1/plotguided.json').open('xb') as f:f.write(data)
print(json.dumps({'sha256':sha(data),'comparisons':out,'states':states}))
