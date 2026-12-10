"""Project the retained Dryad ladder aggregate without individual records."""
import argparse,hashlib,json
from pathlib import Path
SOURCE_SHA='b8e51f94851165d60688ef157041c0dac6801cba229d16ba5e67373b2c87a6b5'
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();raw=args.input.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE_SHA: raise ValueError('Aggregate changed')
    x=json.loads(raw)
    out={'policy':'dryad_ladder_development_public_projection_v1','dev_stories':x['dev_stories'],
         'statuses':x['statuses'],'projected_state_changes':x['projected_state_changes'],
         'stories_with_changes':x['stories_with_changes'],'common_score_difference':x['common_score_difference'],
         'axes':x['axes'],'source_aggregate_sha256':SOURCE_SHA}
    data=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with args.output.open('xb') as f:f.write(data)
    print(hashlib.sha256(data).hexdigest())
if __name__=='__main__':main()