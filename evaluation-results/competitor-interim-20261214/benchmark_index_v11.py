"""Add the matched poetry imagery study to the existing comparison index."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

PINS={'aggregate-v1.json':'7ab9bf6ac85113bf75982b46e4bf834c4a475912b5844127d13be98086bca400',
      'recount-v1.json':'55d69e6ac753f7e196ddf2bae33413581ee48a3cad409555fc73a3144733cba2'}
def main():
    p=argparse.ArgumentParser();p.add_argument('--evaluation-root',type=Path,required=True)
    root=p.parse_args().evaluation_root.resolve()
    previous=json.loads(subprocess.run([sys.executable,str(root/'competitor-interim-20261214/benchmark_index_v10.py'),
        '--evaluation-root',str(root)],check=True,capture_output=True).stdout)
    if previous['schema']!='cwr_selected_competitor_index_v10':raise ValueError('Previous index differs')
    base=root/'hbq-poetry-imagery-matched-20261215'
    data={}
    for name,pin in PINS.items():
        raw=(base/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Source changed: '+name)
        data[name]=json.loads(raw)
    a=data['aggregate-v1.json'];r=data['recount-v1.json'];n=a['strict_matched_pairs']
    if n!=r['counts']['strict'] or a['reference_ties']!=r['counts']['reference_ties']:
        raise ValueError('Pair denominator differs')
    for source,method in [('cwr','cwr'),('direct','direct'),('pairwise','candidate')]:
        if Fraction(r['credits'][source])/n!=Fraction(a['mean_credit'][method]['exact']):
            raise ValueError('Matched credit differs')
    if a['matched_score_endpoints']['cwr']['exact_ceiling']!=r['exact_ceiling_counts']['cwr_ceiling']:
        raise ValueError('Endpoint count differs')
    out={'schema':'cwr_selected_competitor_index_v11','base_index_v10':previous,
         'additional_sources':{name:{'path':'hbq-poetry-imagery-matched-20261215/'+name,'sha256':pin} for name,pin in PINS.items()},
         'poetry_imagery':a,'scope':'Selected matched development comparisons; not a pooled or complete benchmark.'}
    sys.stdout.buffer.write((json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
if __name__=='__main__':main()
