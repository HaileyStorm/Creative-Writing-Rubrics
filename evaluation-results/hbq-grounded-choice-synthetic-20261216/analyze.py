"""Aggregate the replayed synthetic contrast experiment, without source text."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('prediction',type=Path)
parser.add_argument('--sha256',required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
raw=args.prediction.read_bytes()
if sha256(raw).hexdigest()!=args.sha256: raise ValueError('Prediction hash differs')
data=json.loads(raw)
if data['policy']!='grounded_choice_predictions_v1' or data['planned']!=16:
    raise ValueError('Wrong prediction contract')
cells={}
for row in data['cases']:
    key=(row['pair'],row['version'],row['order'])
    if key in cells: raise ValueError('Duplicate cell')
    cells[key]=row
if len(cells)!=16: raise ValueError('Wrong case inventory')
results={}
for arm in ('original','revised'):
    totals={'intended':0,'tie':0,'opposite':0,'unavailable':0}
    for pair in range(1,5):
        a=cells[(pair,'grounded',arm)]; b=cells[(pair,'contrast',arm)]
        if a['state']!='completed' or b['state']!='completed' or a['choice'] is None or b['choice'] is None:
            totals['unavailable']+=1
        elif a['choice']>b['choice']: totals['intended']+=1
        elif a['choice']==b['choice']: totals['tie']+=1
        else: totals['opposite']+=1
    completed=[x for x in data['cases'] if x['order']==arm and x['state']=='completed']
    totals['choice_0_1_2_null']=[sum(x['choice']==s for x in completed) for s in (0,1,2,None)]
    results[arm]=totals
healer_a=cells[(2,'grounded','revised')]; healer_b=cells[(2,'contrast','revised')]
healer=(healer_a['state']=='completed' and healer_b['state']=='completed' and
        healer_a['choice'] is not None and healer_b['choice'] is not None and healer_a['choice']>healer_b['choice'])
complete=all(x['state']=='completed' for x in data['cases'])
screen=(results['revised']['intended']>=3 and results['original']['intended']<4 and healer) if complete else None
result={'policy':'grounded_choice_synthetic_aggregate_v1','predictions_sha256':args.sha256,
        'completed':data['completed'],'planned':16,'pairs':4,'arms':results,
        'revised_implicit_healer_intended':healer if complete else None,'exploratory_screen_met':screen,
        'limitations':['assistant-authored contrasts are not human judgments',
         'phrasing and meaning differ within pairs','four pairs cannot establish generalization or expert alignment']}
out=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
with args.output.open('xb') as f: f.write(out)
print(json.dumps({'aggregate_sha256':sha256(out).hexdigest(),'screen':screen}))
