"""Count saved domain-verdict states per question, without reading human references."""
from collections import Counter, defaultdict
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PIN = '324257298df306a14e57b62326457fbaf2a58c3ec3ffd849c5d74046ab04b236'
raw = (ROOT / 'predictions-continuation-v1.private.json').read_bytes()
if hashlib.sha256(raw).hexdigest() != PIN: raise ValueError('Prediction freeze differs')
data = json.loads(raw)
counts = defaultdict(Counter)
membership = None
outlines = 0
for case in data['cases']:
    for plot in case['plots']:
        rows = [q for d in plot['score']['domains'] for q in d['questions']]
        ids = [q['question_id'] for q in rows]
        if len(ids) != len(set(ids)): raise ValueError('Duplicate question')
        if membership is None: membership = set(ids)
        if set(ids) != membership: raise ValueError('Different question inventory')
        for q in rows:
            state = q['verdict']
            if state not in ('YES', 'NO', 'CANNOT_ASSESS', 'NOT_APPLICABLE'):
                raise ValueError('Unexpected verdict')
            counts[q['question_id']][state] += 1
        outlines += 1
if (outlines, len(membership)) != (30, 78): raise ValueError('Unexpected scope')
result = {'policy':'doc_plot_question_state_counts_v1', 'prediction_sha256':PIN,
          'outlines':outlines, 'domain_questions':len(membership),
          'questions':{key:dict(counts[key]) for key in sorted(counts)},
          'limits':'Counts of saved judgments only; applicability, evidential support and human alignment are not verified.'}
encoded = (json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
with (ROOT/'question-state-counts-v1.json').open('xb') as f: f.write(encoded)
print(json.dumps({'sha256':hashlib.sha256(encoded).hexdigest(), 'outlines':outlines, 'questions':len(membership)}))
