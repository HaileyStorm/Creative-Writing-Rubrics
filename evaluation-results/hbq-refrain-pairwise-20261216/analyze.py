"""Summarize the six receipt-verified paired judgments without publishing passages."""
from collections import Counter
import argparse,hashlib,json
from pathlib import Path

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--study-dir',type=Path,required=True)
ap.add_argument('--prior-dir',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
args=ap.parse_args()
here=args.study_dir
old=args.prior_dir
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(path,pin):
    raw=path.read_bytes()
    if sha(raw)!=pin:raise ValueError('Input differs: '+path.name)
    return json.loads(raw)
plan=read(here/'prepared/plan.json','90f418c5d5f6d2b58387aa871a9e0c96ca5dad2e650dd8a6fa5cf8a5a77b50df')
prediction=read(here/'predictions.private.json','c85859973fbc134d394f7ef1c7c559d6c53db72e5b6107bd8cad7db194bd2166')
mapping=read(old/'mapping.private.json','767c045d3dc34b69dec3d1a837e5b9f01a3a3267f815893706efbbbf79f558a9')
prior=read(old/'aggregate-v1.json','1cc07ee61405580166e8b0a40e15fb7f40a519fc924d020a87c4b45c08b2de3c')
if prediction['run_status']!='completed' or prediction['native_receipts_replayed']!=6 or len(prediction['rows'])!=6:raise ValueError('Incomplete result')
rows={(r['pair'],r['order']):r for r in prediction['rows']}
if len(rows)!=6:raise ValueError('Duplicate order')
counts=Counter(); both=Counter(); cross=Counter()
for pair in plan['pairs']:
    labels=[mapping[pair['left_story_id']],mapping[pair['right_story_id']]]
    if labels[0][0]!=labels[1][0] or {x.split('-')[1] for x in labels}!={'functional','static'}:raise ValueError('Pair binding differs')
    outcomes=[]
    for order in ('ab','ba'):
        choice=rows[(pair['pair'],order)]['choice']
        if choice in ('TIE','CANNOT_ASSESS'): outcome=choice.lower()
        else:
            shown=labels if order=='ab' else labels[::-1]
            outcome=shown[0 if choice=='A' else 1].split('-')[1]
        outcomes.append(outcome);counts[outcome]+=1
    if outcomes[0]==outcomes[1]:both[outcomes[0]]+=1
    else:both['order_disagreement']+=1
    previous=next(r for r in prior['pairs'] if r['pair']==labels[0][0])
    cross[previous['outcome']+'__'+('same_'+outcomes[0] if outcomes[0]==outcomes[1] else 'order_disagreement')]+=1
result={'policy':'refrain_pairwise_synthetic_development_v1','pairs':len(plan['pairs']),'orders':len(rows),
        'order_choices':dict(counts),'two_order_consistency':dict(both),'prior_economy_vs_pairwise':dict(cross),
        'prior_economy_outcomes':prior['score_comparisons'],
        'prior_repetition_control':'Lower repeated-four-word-window fraction favored the intended functional variant in all three.',
        'limitations':['Three synthetic, outcome-exposed pairs; intended distinction is not a human quality reference.',
                       'Comparative question was designed after seeing previous outcomes and is narrower than overall writing quality.',
                       'A blind agent previously noted plausible artistic purposes for the static variants; repetition itself is not a defect.',
                       'The lexical control also selected the intended functional variant in all pairs; no causal interpretation or general superiority follows.'],
        'prediction_sha256':'c85859973fbc134d394f7ef1c7c559d6c53db72e5b6107bd8cad7db194bd2166',
        'plan_sha256':'90f418c5d5f6d2b58387aa871a9e0c96ca5dad2e650dd8a6fa5cf8a5a77b50df',
        'prior_aggregate_sha256':'1cc07ee61405580166e8b0a40e15fb7f40a519fc924d020a87c4b45c08b2de3c'}
raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
out=args.output
with out.open('xb') as f:f.write(raw)
print(json.dumps({'sha256':sha(raw),'two_order_consistency':dict(both),'order_choices':dict(counts)}))
