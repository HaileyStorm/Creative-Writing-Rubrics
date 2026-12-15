"""Recount the Plot-guided local-sequence finding from saved scores."""
import hashlib,json
from fractions import Fraction
from pathlib import Path
s=Path(__file__).resolve().parent.parent/'plotguided-confirmation-20261215';d=Path(__file__).resolve().parent/'result-v1'
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(path,pin):
    b=path.read_bytes()
    if sha(b)!=pin:raise ValueError('Changed input')
    return json.loads(b)
p=load(s/'predictions-v1.private.json','9ef1bf259c831ca399a4ac474e32d58fa6b1192898f635ee120a85bfc106e173')
r=load(s/'references-v1.private.json','ef01d35f253c852268e8360b15c2606a77f45cef095c841ebfcdff0666598591')
a=load(d/'plotguided.json','b3dbceeb4bf8e69f66785ebd7a8a28d964e708584eefeba0a6d4d97a846416c3')
rows=[];difficulty={}
for i,(x,y) in enumerate(zip(p['rows'],r['rows'],strict=True),1):
    if x['ordinal']!=i or y['ordinal']!=i or x['sourceKey']!=y['sourceKey']:raise ValueError('Identity mismatch')
    q=load(s/f'live-plotguided-v1/case-{i:03d}/cwr/score.json',x['cwr']['score_sha256'])['domains'][0]['questions']
    local=[v for v in q if v['question_id'].endswith('.local_sequence')]
    difficulty_q=[v for v in q if v['question_id'].endswith('.intentional_difficulty')]
    if len(local)!=1 or len(difficulty_q)!=1 or local[0]['verdict'] not in ('YES','NO'):raise ValueError('Unexpected criteria')
    state=difficulty_q[0]['verdict'];difficulty[state]=difficulty.get(state,0)+1
    confidence=Fraction(str(local[0]['confidence']));value=confidence if local[0]['verdict']=='YES' else 1-confidence
    rows.append((Fraction(y['human_mean']),value))
c={'correct':0,'tie':0,'opposite':0,'reference_tie':0}
for i,x in enumerate(rows):
    for y in rows[i+1:]:
        target=(x[0]>y[0])-(x[0]<y[0])
        if not target:c['reference_tie']+=1;continue
        value=(x[1]>y[1])-(x[1]<y[1])
        c['tie' if not value else 'correct' if value==target else 'opposite']+=1
expected=a['comparisons']['only:core.coherence_and_comprehensibility.local_sequence']
if any(c[k]!=expected[k] for k in c) or difficulty!=a['question_states']['core.coherence_and_comprehensibility.intentional_difficulty']:raise ValueError('Recount differs')
raw=(json.dumps({'local_sequence':c,'intentional_difficulty':difficulty},sort_keys=True,indent=2)+'\n').encode()
with (d/'plotguided-recount.json').open('xb') as f:f.write(raw)
print(json.dumps({'sha256':sha(raw),'local_sequence':c,'intentional_difficulty':difficulty}))
