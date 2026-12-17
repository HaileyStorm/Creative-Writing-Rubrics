"""Analyze fixed synthetic state-tracking cases after prediction freeze."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import argparse
import json

here=Path(__file__).parent
def read(path,pin):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=pin:raise ValueError('Input changed: '+path.name)
    return json.loads(raw)
def main():
    p=argparse.ArgumentParser();p.add_argument('--prediction-sha256',required=True);p.add_argument('--stimuli-sha256',required=True);args=p.parse_args()
    pred=read(here/'predictions-combined-v1.private.json',args.prediction_sha256)
    source=read(here/'stimuli.private.json',args.stimuli_sha256)
    if pred['policy']!='state_change_robustness_combined_v1' or pred['planned_cases']!=8 or pred['reference_values_interpreted'] is not False:
        raise ValueError('Prediction policy differs')
    cases={x['blind_id']:x for x in source['cases']}
    if len(cases)!=8 or len({x['case_key'] for x in cases.values()})!=8:raise ValueError('Case inventory differs')
    rows={}
    for row in pred['rows']:
        key=row['sourceKey'].removeprefix('synthetic-')
        if key not in cases or key in rows or row['story_sha256']!=cases[key]['text_sha256']:
            raise ValueError('Prediction binding differs')
        if row['direct'] is not None and (type(row['direct']) is not int or row['direct'] not in (0,1,2)):
            raise ValueError('Candidate value differs')
        rows[key]=row
    known=Counter();uncertain=Counter()
    for key,case in cases.items():
        dest=uncertain if case['expected'] is None else known
        if key not in rows:dest['missing']+=1
        elif case['expected'] is None:dest['abstained' if rows[key]['direct'] is None else 'asserted']+=1
        elif rows[key]['direct'] is None:dest['abstained']+=1
        elif rows[key]['direct']==case['expected']:dest['correct']+=1
        else:dest['incorrect']+=1
    by_key={case['case_key']:key for key,case in cases.items()}
    if set(by_key)!={'lamp-changing','lamp-stable','basin-changing','basin-stable','seat-changing','seat-stable','door-unknown','dial-unknown'}:
        raise ValueError('Case identities differ')
    comparison={}
    for method in ('canonical','confidence','candidate','word_count'):
        counts=Counter()
        for group in ('lamp','basin','seat'):
            a,b=rows.get(by_key[group+'-changing']),rows.get(by_key[group+'-stable'])
            if a is None or b is None:counts['missing']+=1;continue
            def value(row):
                return {'canonical':row['cwr']['canonical'],'confidence':row['cwr']['confidence_projection'],
                        'candidate':row['direct'],'word_count':row['words']}[method]
            x,y=value(a),value(b)
            if x is None or y is None:counts['missing']+=1;continue
            if isinstance(x,bool) or isinstance(y,bool):raise ValueError('Boolean score')
            x,y=Fraction(str(x)),Fraction(str(y))
            counts['changing_higher' if x>y else 'tie' if x==y else 'stable_higher']+=1
        comparison[method]={k:counts[k] for k in ('changing_higher','tie','stable_higher','missing')}
    out={'policy':'state_change_robustness_analysis_v1','planned_cases':8,'completed_cases':len(rows),'known_cases':6,'uncertain_cases':2,
         'prediction_sha256':args.prediction_sha256,'stimuli_sha256':args.stimuli_sha256,
         'analyzer_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),
         'known':{k:known[k] for k in ('correct','incorrect','abstained','missing')},
         'uncertain':{k:uncertain[k] for k in ('abstained','asserted','missing')},'pairs':comparison,
         'limitations':'Small synthetic focal-state diagnostic with agent-reviewed conditions, known shortcut risks and no human-quality reference.'}
    raw=(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with (here/'aggregate-v1.json').open('xb') as f:f.write(raw)
    print(json.dumps({'aggregate_sha256':sha256(raw).hexdigest(),'known':out['known'],'uncertain':out['uncertain'],'pairs':comparison},sort_keys=True))
if __name__=='__main__':main()
