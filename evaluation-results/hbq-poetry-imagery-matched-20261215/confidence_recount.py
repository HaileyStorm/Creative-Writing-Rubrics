"""Independent float-based recount of the confidence projection's pair outcomes."""
import argparse
import sys
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('--study-root',type=Path,required=True)
ROOT=parser.parse_args().study_root.resolve()
def get(name,pin):
    b=(ROOT/name).read_bytes()
    if hashlib.sha256(b).hexdigest()!=pin:raise ValueError('Input changed')
    return json.loads(b)
p=get('predictions-combined-v1.private.json','4166e29ade216899e7576541422f12d4de1826c1916a1af588989c57da09c4f5')
r=get('references-combined-v1.private.json','c2551e3f5ad6b1de119f85aa91d4198dbd184ddda5499e7b5cc5decc66f93ff9')
m=get('prepared-v1/manifest.private.json','eb9f5856324f6b896c062c6040b3a9176dc0df2ef54e63a46efac15b549b8d69')
scores={}
for row in p['results']:
    if row['kind']!='cwr':continue
    live='live-imagery-v1' if row['ordinal']<=6 else 'live-imagery-suffix-v1'
    path=ROOT/live/row['case']/'cwr/score.json';raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=row['score_sha256']:raise ValueError('Score changed')
    q=json.loads(raw)['domains'][0]['questions'];q=[x for x in q if x['verdict'] in ('YES','NO')]
    scores[row['case']]=sum(x['weight']*(x['confidence'] if x['verdict']=='YES' else 1-x['confidence']) for x in q)/sum(x['weight'] for x in q)
reference={x['case']:Fraction(x['mean_exact']) for x in r['aggregates'] if x['mean_exact'] is not None}
count=Counter()
for pair in m['pairs']:
    if pair['pair'] not in r['matched_pairs']:continue
    a,b=pair['first_case'],pair['second_case']
    if a not in reference or b not in reference:continue
    h=(reference[a]>reference[b])-(reference[a]<reference[b])
    if not h:count['reference_tie']+=1;continue
    v=(scores[a]>scores[b])-(scores[a]<scores[b])
    count['model_tie' if not v else 'correct' if v==h else 'wrong']+=1
if dict(count)!={'correct':6,'wrong':6,'reference_tie':1}:raise ValueError('Recount disagrees')
sys.stdout.buffer.write((json.dumps({'counts':dict(count),'strict_pairs':count['correct']+count['wrong']+count['model_tie'],
                  'scope':'Float arithmetic recount of existing frozen records; no bootstrap or native replay.'},sort_keys=True)+'\n').encode())
