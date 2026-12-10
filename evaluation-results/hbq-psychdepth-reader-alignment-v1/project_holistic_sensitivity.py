"""Project a retained PsychDepth sensitivity aggregate without individual data."""
import argparse,hashlib,json
from pathlib import Path
SOURCE_SHA='34d2ae5563101090ab02edf5453d2bd42a7a0e505601f388e6810cac69a80dc9'
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();raw=a.input.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE_SHA:raise ValueError('Aggregate changed')
    x=json.loads(raw)
    out={'policy':'psychdepth_holistic_zero_public_projection_v1','cases':x['cases'],'premises':x['premises'],
        'pairs':x['pairs'],'status_transitions':x['status_transitions'],
        'equal_premise_credit':x['equal_premise_credit'],
        'pooled_spearman_reader_mean':x['pooled_spearman_reader_mean'],'source_aggregate_sha256':SOURCE_SHA}
    data=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with a.output.open('xb') as f:f.write(data)
    print(hashlib.sha256(data).hexdigest())
if __name__=='__main__':main()