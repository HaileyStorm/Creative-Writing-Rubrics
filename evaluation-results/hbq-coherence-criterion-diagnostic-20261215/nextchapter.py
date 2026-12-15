"""Test the post-hoc coherence criterion signal on exposed Next Chapter panels."""
import hashlib,json
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
here=Path(__file__).resolve().parent; source=here.parent/'nextchapter-coherence-20261214'
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(path,pin):
    raw=path.read_bytes()
    if sha(raw)!=pin:raise ValueError('Changed source')
    return json.loads(raw)
p=load(source/'predictions-v1.private.json','a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da')
r=load(source/'references-released_scalar_coherence_v1.private.json','779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67')
if r['prediction_freeze_sha256']!='a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da':raise ValueError('Freeze mismatch')
groups=defaultdict(list);states=Counter()
for i,(x,y) in enumerate(zip(p['cases'],r['cases'],strict=True),1):
    if x['ordinal']!=i or any(x[k]!=y[k] for k in ('ordinal','population','context_ordinal','case_id','condition_sha256','story_sha256')) or y['state']!='accepted':raise ValueError('Case mismatch')
    if x['canonical'] is None or x['confidence_projection'] is None or x['direct'] is None:continue
    score=load(source/f'live-nextchapter-coherence-v1/case-{i:03d}/cwr/score.json',x['score_sha256'])
    q=score['domains'][0]['questions'];ids=[z['question_id'] for z in q]
    if len(q)!=7 or len(set(ids))!=7:raise ValueError('Question set differs')
    numerator=denominator=Fraction(); local=None
    for z in q:
        state=z['verdict']
        if z['question_id'].endswith('.intentional_difficulty'):states[state]+=1
        if state not in ('YES','NO'):
            if state not in ('NOT_APPLICABLE','CANNOT_ASSESS'):raise ValueError('Unexpected state')
            continue
        conf=Fraction(str(z['confidence']));weight=Fraction(str(z['weight']))
        if not 0<=conf<=1 or weight<=0:raise ValueError('Invalid confidence or weight')
        value=conf if state=='YES' else 1-conf
        numerator+=weight*value;denominator+=weight
        if z['question_id'].endswith('.local_sequence'):local=value
    full=numerator/denominator if denominator else None
    if full!=Fraction(x['confidence_projection']) or Fraction(str(score['final_score']['observed']))!=Fraction(str(x['canonical'])):raise ValueError('Frozen score mismatch')
    groups[(x['population'],x['context_ordinal'])].append({'human':Fraction(y['target']),'canonical':Fraction(str(x['canonical'])),
      'full':full,'local':local,'direct':Fraction(str(x['direct']))})
results={}
for population in ('crowdsource','inhouse'):
    subset=[v for (pop,_),v in sorted(groups.items()) if pop==population]
    if len(subset)!=12:raise ValueError('Missing context')
    all_counts={k:Counter() for k in ('canonical','full','local','direct')}; means={k:[] for k in all_counts};strict_total=human_ties=0
    for context in subset:
        count={k:Counter() for k in all_counts}
        for a,b in combinations(context,2):
            h=(a['human']>b['human'])-(a['human']<b['human'])
            if not h:human_ties+=1;continue
            strict_total+=1
            for k in count:
                if a[k] is None or b[k] is None:count[k]['unavailable']+=1;continue
                d=(a[k]>b[k])-(a[k]<b[k]);count[k]['tie' if not d else 'correct' if d==h else 'opposite']+=1
        for k,c in count.items():
            all_counts[k].update(c);n=c['correct']+c['tie']+c['opposite']
            if n:means[k].append(Fraction(2*c['correct']+c['tie'],2*n))
    results[population]={'cases':sum(map(len,subset)),'contexts':len(subset),'strict_pairs':strict_total,'human_ties':human_ties,
        'methods':{k:{'counts':dict(all_counts[k]),'equal_context_credit':float(sum(means[k],Fraction())/len(means[k])) if means[k] else None,
                      'eligible_contexts':len(means[k])} for k in all_counts}}
if results['crowdsource']['cases']!=47 or results['crowdsource']['strict_pairs']!=61 or abs(results['crowdsource']['methods']['full']['equal_context_credit']-0.7833333333333333)>1e-12:raise ValueError('Published crowd total differs')
data=(json.dumps({'policy':'nextchapter_criterion_diagnostic_v1','prediction_sha256':'a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da',
                 'reference_sha256':'779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67',
                 'populations':results,'intentional_difficulty_states':dict(states),
                 'limits':'Post-hoc already opened source; score is extracted from a seven-question prompt. Each context contributes equally; pairs share stories and readers.'},sort_keys=True,indent=2)+'\n').encode()
with (here/'result-v1/nextchapter.json').open('xb') as f:f.write(data)
print(json.dumps({'sha256':sha(data),'populations':results,'states':dict(states)}))
