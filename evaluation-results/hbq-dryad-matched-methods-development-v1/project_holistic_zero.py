"""Project the retained Dryad zero-weight sensitivity into an anonymous aggregate."""
import argparse,hashlib,json
from pathlib import Path
SOURCE_SHA='c81153074d0605d01e3865459faf1f40c8fd5c57500a2cd3e185d726f79ad0b3'
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();raw=a.input.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE_SHA:raise ValueError('Aggregate changed')
    x=json.loads(raw)
    out={'policy':'dryad_holistic_zero_public_projection_v1','stories':x['stories'],'common_scored':x['common_scored'],
        'baseline_scored':x['baseline_scored'],'alternative_scored':x['alternative_scored'],
        'score_delta':x['score_delta'],'strict_pair_reversals':x['strict_pair_reversals'],
        'axes':x['axes'],'source_aggregate_sha256':SOURCE_SHA}
    data=(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with a.output.open('xb') as f:f.write(data)
    print(hashlib.sha256(data).hexdigest())
if __name__=='__main__':main()