"""Project a saved synthetic-imagery study to aggregate counts only."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

SOURCE = '952591566318de2834471b9fe9d2814ec7ee4c237086665f1ba3091cd212eb2b'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('aggregate',type=Path)
    args=parser.parse_args()
    raw=args.aggregate.read_bytes()
    if sha256(raw).hexdigest()!=SOURCE:raise ValueError('Private aggregate differs')
    data=json.loads(raw)
    if data['policy']!='synthetic_imagery_edit_result_v1' or set(data['families'])!={'A','B'}:
        raise ValueError('Unexpected study coverage')
    families=list(data['families'].values())
    transitions={}
    for family in families:
        for key,(before,after) in family['criterion_transitions'].items():
            transitions.setdefault(key,Counter())[before+'->'+after]+=1
    if len(transitions)!=6 or any(sum(c.values())!=2 for c in transitions.values()):
        raise ValueError('Unexpected criterion coverage')
    values={arm:[f['vivid_minus_plain'][arm] for f in families] for arm in ('canonical','direct')}
    if any(not isinstance(v,(int,float)) for xs in values.values() for v in xs):raise ValueError('Incomplete scores')
    result={'policy':'synthetic_imagery_aggregate_projection_v1','source_sha256':SOURCE,
            'families':2,'poems':4,'planned_arms':8,'completed_arms':8,
            'score_differences':{name:{'vivid_higher':sum(x>0 for x in vals), 'tied':sum(x==0 for x in vals),
                                       'vivid_lower':sum(x<0 for x in vals), 'range':[min(vals),max(vals)]}
                                 for name,vals in values.items()},
            'criterion_transitions':{k:dict(sorted(v.items())) for k,v in sorted(transitions.items())},
            'limitations':'Two experimenter-authored pairs; no human ratings. The rewrites change wording, length and content as well as sensory detail. One judgment per arm; no independent validation, causal isolation, generalization or promotion follows.'}
    print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))

if __name__=='__main__':main()
