"""Recount the full and referent-excluded scores using direct pair arithmetic."""
import hashlib,json
from fractions import Fraction
from pathlib import Path

v=Path(__file__).resolve().parent.parent
s=v/'cohesentia-reserve-20261215'
sha=lambda x:hashlib.sha256(x).hexdigest()
def load(path,pin):
    raw=path.read_bytes()
    if sha(raw)!=pin:raise ValueError('Input changed')
    return json.loads(raw)
p=load(s/'predictions-v1.private.json','4ebd9c4b3eed0b2a8e71425caf0e00614314c68d1ea70a39edf62048e8ae47e6')
r=load(s/'references-v1.private.json','81b55120a400ad64035c8c8507bf92780b6366a4c36d693243aa2d9343239652')
summary=load(Path(__file__).resolve().parent/'result-v1/aggregate.json','ef600db3243b6f14e3044a8084b4ee6133d875a5a2e336dfd27171747fd48a84')
rows=[]; states={}
for i,(prediction,reference) in enumerate(zip(p['rows'],r['rows'],strict=True),1):
    if prediction['ordinal']!=i or reference['ordinal']!=i or prediction['sourceKey']!=reference['sourceKey'] or prediction['storyID']!=reference['storyID']:raise ValueError('Case mismatch')
    score=load(s/f'live-cohesentia-v1/case-{i:03d}/cwr/score.json',prediction['cwr']['score_sha256'])
    parts=[];count=0
    for question in score['domains'][0]['questions']:
        if question['question_id'].endswith('.intentional_difficulty'):
            state=question['verdict'];states[state]=states.get(state,0)+1
        if question['verdict'] not in ('YES','NO'):continue
        c=Fraction(str(question['confidence'])); w=Fraction(str(question['weight']))
        parts.append((question['question_id'],w,c if question['verdict']=='YES' else 1-c));count+=1
    if not count:raise ValueError('No applicable criteria')
    def calc(exclude):
        chosen=[x for x in parts if not x[0].endswith(exclude)] if exclude else parts
        return sum((w*c for _,w,c in chosen),Fraction())/sum((w for _,w,c in chosen),Fraction())
    full=calc(''); reduced=calc('.referents')
    if full!=Fraction(prediction['cwr']['confidence_projection']):raise ValueError('Projection mismatch')
    rows.append((reference['holistic']['consensus'],full,reduced))
counts={'full':{'correct':0,'tie':0,'opposite':0},'without_referents':{'correct':0,'tie':0,'opposite':0}}
for i,a in enumerate(rows):
    for b in rows[i+1:]:
        if a[0]==b[0]:continue
        for method,j in [('full',1),('without_referents',2)]:
            value=(a[j]>b[j])-(a[j]<b[j]); target=(a[0]>b[0])-(a[0]<b[0])
            counts[method]['tie' if not value else 'correct' if value==target else 'opposite']+=1
expected=summary['comparisons']['holistic']['all']
for key,source in [('full','full'),('without_referents','without:core.coherence_and_comprehensibility.referents')]:
    if any(counts[key][k]!=expected[source][k] for k in counts[key]):raise ValueError('Recount differs')
if states!=summary['question_states']['core.coherence_and_comprehensibility.intentional_difficulty']:raise ValueError('State count differs')
data=(json.dumps({'policy':'cohesentia_criterion_recount_v1','counts':counts,'intentional_difficulty':states},sort_keys=True,indent=2)+'\n').encode()
with (Path(__file__).resolve().parent/'result-v1/recount.json').open('xb') as f:f.write(data)
print(json.dumps({'sha256':sha(data),'counts':counts,'intentional_difficulty':states}))
