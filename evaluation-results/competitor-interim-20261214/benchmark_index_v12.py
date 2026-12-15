"""Add the post-hoc imagery confidence comparison to the existing index."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

PINS={'confidence-posthoc-v1.json':'e8cbffe2456facf494d4020ffad2e88992ce6c56636818d0e7c03054f794fcfd',
      'confidence-recount-v1.json':'61e9af455b0f8109b98129aa41e8408c883d1dc10340f3ae41e0507091ba9931'}
def main():
    p=argparse.ArgumentParser();p.add_argument('--evaluation-root',required=True,type=Path)
    root=p.parse_args().evaluation_root.resolve()
    previous=json.loads(subprocess.run([sys.executable,str(root/'competitor-interim-20261214/benchmark_index_v11.py'),
        '--evaluation-root',str(root)],check=True,capture_output=True).stdout)
    if previous['schema']!='cwr_selected_competitor_index_v11':raise ValueError('Previous index differs')
    base=root/'hbq-poetry-imagery-matched-20261215';data={}
    for name,pin in PINS.items():
        raw=(base/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Source changed: '+name)
        data[name]=json.loads(raw)
    a=data['confidence-posthoc-v1.json'];r=data['confidence-recount-v1.json'];n=a['strict_pairs']
    if (n!=previous['poetry_imagery']['strict_matched_pairs'] or n!=r['strict_pairs']
        or (a['counts']['projection_correct'],a['counts']['projection_wrong'],a['counts']['projection_tie'])
        !=(r['counts']['correct'],r['counts']['wrong'],r['counts'].get('model_tie',0))):
        raise ValueError('Matched counts differ')
    if Fraction(a['mean_credit']['projection']['exact'])!=Fraction(2*r['counts']['correct']+r['counts'].get('model_tie',0),2*n):
        raise ValueError('Confidence credit differs')
    out={'schema':'cwr_selected_competitor_index_v12','base_index_v11':previous,
         'additional_sources':{name:{'path':'hbq-poetry-imagery-matched-20261215/'+name,'sha256':pin} for name,pin in PINS.items()},
         'poetry_imagery_confidence_posthoc':a,
         'scope':'Selected matched development comparisons; not a pooled or complete benchmark.'}
    sys.stdout.buffer.write((json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
if __name__=='__main__':main()
