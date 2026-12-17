"""Analyze a joined state-tracking diagnostic without exposing passages."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import argparse
import json

here=Path(__file__).parent
def read(path,expected):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=expected:raise ValueError('Input changed: '+path.name)
    return json.loads(raw)
def main():
    p=argparse.ArgumentParser();p.add_argument('--prediction-sha256',required=True);p.add_argument('--stimuli-sha256',required=True);a=p.parse_args()
    pred=read(here/'predictions-v1.private.json',a.prediction_sha256)
    stimuli=read(here/'stimuli.private.json',a.stimuli_sha256)
    if pred['policy']!='state_change_predictions_v1' or pred['planned_cases']!=6 or pred['reference_values_interpreted'] is not False:
        raise ValueError('Prediction binding differs')
    items={x['blind_id']:x for x in stimuli['cases'] if x['pair']!='ferry'}
    if len(items)!=6:raise ValueError('Stimulus membership differs')
    pairs={}
    for x in items.values():
        group=pairs.setdefault(x['pair'],{})
        if x['intended'] in group:raise ValueError('Duplicate direction')
        group[x['intended']]=x['blind_id']
    if len(pairs)!=3 or any(set(x)!={'changing','unchanged'} for x in pairs.values()):raise ValueError('Pair map differs')
    rows={}
    for row in pred['rows']:
        if not row['sourceKey'].startswith('synthetic-'):raise ValueError('Source key differs')
        key=row['sourceKey'][len('synthetic-'):]
        if key not in items or key in rows or row['story_sha256']!=items[key]['text_sha256']:raise ValueError('Case identity differs')
        rows[key]={'canonical':row['cwr']['canonical'], 'confidence':row['cwr']['confidence_projection'],
                   'candidate':row['direct'], 'word_count':row['words']}
    result={}
    for name in ('canonical','confidence','candidate','word_count'):
        counts=Counter()
        for group in pairs.values():
            positive,negative=rows.get(group['changing']),rows.get(group['unchanged'])
            if positive is None or negative is None or positive[name] is None or negative[name] is None:
                counts['missing']+=1;continue
            positive_value,negative_value=positive[name],negative[name]
            if isinstance(positive_value,bool) or isinstance(negative_value,bool):raise ValueError('Boolean score')
            positive_value,negative_value=Fraction(str(positive_value)),Fraction(str(negative_value))
            counts['correct' if positive_value>negative_value else 'tie' if positive_value==negative_value else 'reverse']+=1
        result[name]={key:counts[key] for key in ('correct','tie','reverse','missing')}
    out={'policy':'state_change_diagnostic_analysis_v1','planned_pairs':3,'completed_cases':len(rows),
         'prediction_sha256':a.prediction_sha256,'stimuli_sha256':a.stimuli_sha256,
         'analyzer_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'methods':result,
         'limitations':'Project-authored factual diagnostic, three pairs, explicit focus and independently agent-reviewed directions; not literary quality, human alignment, general performance or proof of reasoning.'}
    raw=(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with (here/'aggregate-v1.json').open('xb') as f:f.write(raw)
    print(json.dumps({'aggregate_sha256':sha256(raw).hexdigest(),'methods':result,'completed_cases':len(rows)},sort_keys=True))
if __name__=='__main__':main()
