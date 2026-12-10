"""Project a retained 100-bank state census into an anonymous aggregate."""
import argparse,hashlib,json
from pathlib import Path
SOURCE_SHA='4f85142cecd0556563b9d733951568ef3a454eb614dc309e9fdc43ad649e59cb'
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();raw=a.input.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE_SHA:raise ValueError('Aggregate changed')
    x=json.loads(raw)
    out={'policy':'dryad_grok100_ladder_reachability_public_v1','saved_passes':x['saved_passes'],
        'positions':x['positions'],'threshold_questions_per_pass':x['threshold_questions_per_pass'],
        'threshold_patterns':x['threshold_patterns'],'banks_with_potential_changes':x['banks_with_potential_changes'],
        'potential_changes_by_reason':x['potential_changes_by_reason'],'source_aggregate_sha256':SOURCE_SHA}
    data=(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with a.output.open('xb') as f:f.write(data)
    print(hashlib.sha256(data).hexdigest())
if __name__=='__main__':main()