"""Add matched Sigma source-model tie partitions and prompt-bootstrap sensitivity."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SUMMARY_SHA='ac49cdbfc249df6a37f9096c065b85ae48cdb5d90f874ac4decc28885c2a371f'
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--evaluation-root',required=True,type=Path);root=parser.parse_args().evaluation_root.resolve()
 prior=json.loads(subprocess.run([sys.executable,str(root/'competitor-interim-20261214/benchmark_index_v7.py'),'--evaluation-root',str(root)],check=True,capture_output=True).stdout)
 if prior['schema']!='cwr_selected_competitor_index_v7':raise ValueError('Prior index differs')
 path=root/'hbq-sigma-human-passages-v1/saved-source-model-uncertainty-v1.json';raw=path.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=SUMMARY_SHA:raise ValueError('Saved aggregate differs')
 source=json.loads(raw); rows=source['results']; reference=prior['recomputed_rows']['sigma_all_dimensions_and_saved_models']['dimensions']
 for dimension,models in rows.items():
  for model,item in models.items():
   if (item['planned_cases'],item['groups'],item['matched_pair_reviewer_slots'])!=(25,5,250):raise ValueError('Scope differs')
   expected=reference[dimension]['source_models'][model]['equal_prompt_mean_credit']
   for name,m in item['methods'].items():
    c=m['counts'];n=sum(c[k] for k in ('agreement','opposition','either_tie'))
    if n!=250 or Fraction(2*c['agreement']+c['either_tie'],2*n)!=Fraction(m['mean_credit']['exact']) or abs(m['mean_credit']['decimal']-expected[name])>1e-12:raise ValueError('Partition or source credit differs')
   diff=Fraction(item['methods']['cwr']['mean_credit']['exact'])-Fraction(item['methods']['source_model']['mean_credit']['exact'])
   if diff!=Fraction(item['cwr_minus_source']['exact']) or item['paired_group_bootstrap']['draws']!=3125:raise ValueError('Difference or bootstrap scope differs')
 if len(rows)!=3 or sum(map(len,rows.values()))!=12:raise ValueError('Comparison count differs')
 out={'schema':'cwr_selected_competitor_index_v8','base_index_v7':prior,'additional_source':{'source':'hbq-sigma-human-passages-v1/saved-source-model-uncertainty-v1.json','sha256':SUMMARY_SHA},'sigma_saved_source_models':rows,'scope':'Selected source-bound development comparisons; not a pooled or complete benchmark.','limits':source['limitations']}
 sys.stdout.buffer.write((json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
if __name__=='__main__':main()
