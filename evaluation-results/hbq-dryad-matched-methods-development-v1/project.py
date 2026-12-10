"""Project two retained aggregate analyses into an anonymous public summary."""
import argparse
import hashlib
import json
from pathlib import Path

MATCHED_SHA='970187b33e32f657ea866424af29a3ccdfbfe1f5615e4f138507a9efe7bad495'
SENSITIVITY_SHA='a4d2b4c557c7c443daa85e8fe102be555d613bfb7ef3dff4908cb2751b2e2139'

def load(path, expected):
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=expected: raise ValueError('Aggregate changed: '+path.name)
    return json.loads(data)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--matched',type=Path,required=True)
    p.add_argument('--sensitivity',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    matched=load(args.matched,MATCHED_SHA);sensitivity=load(args.sensitivity,SENSITIVITY_SHA)
    if (matched['three_way_complete_stories'],matched['four_way_complete_stories'],
        matched['three_way_story_pairs'],matched['four_way_story_pairs'])!=(12,10,66,45):
        raise ValueError('Unexpected denominators')
    for axis in ('well_written','enjoyed'):
        for model,prefix in (('grok_reconstruction','grok'),('historical_sol','sol')):
            if matched['three_way'][axis][model]['spearman'] != sensitivity['axes'][axis][prefix+'_rho_on_12']:
                raise ValueError('Matched and sensitivity results disagree')
    out={'policy':'dryad_matched_development_public_projection_v1',
         'three_way_stories':12,'three_way_pairs':66,'four_way_stories':10,'four_way_pairs':45,
         'excluded_provisional_grok_stories':18,
         'three_way':matched['three_way'],'four_way':matched['four_way'],
         'leave_one_out':sensitivity['leave_one_story_out'],
         'source_aggregates_sha256':{'matched':MATCHED_SHA,'sensitivity':SENSITIVITY_SHA}}
    raw=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with args.output.open('xb') as f: f.write(raw)
    print(json.dumps({'output_sha256':hashlib.sha256(raw).hexdigest(),'three_way_stories':12,'four_way_stories':10}))

if __name__=='__main__': main()