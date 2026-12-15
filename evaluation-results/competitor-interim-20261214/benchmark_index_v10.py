"""Add the post-hoc confidence projection to the matched ROC index."""
import argparse
from fractions import Fraction
import hashlib,json
from pathlib import Path
import subprocess,sys

AGG='9f5a4f10c7438d28cd38367c945fde96ad1ca2eaab33e6967e7650e4322d0036'
RECOUNT='59fc34503af653b12ed1615fe3c7c2e2b982abc59dd58d5195709b6890adb1bc'
def load(root,path,pin):
 raw=(root/path).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Source changed')
 return json.loads(raw)
def main():
 p=argparse.ArgumentParser();p.add_argument('--evaluation-root',required=True,type=Path);root=p.parse_args().evaluation_root.resolve()
 previous=json.loads(subprocess.run([sys.executable,str(root/'competitor-interim-20261214/benchmark_index_v9.py'),'--evaluation-root',str(root)],check=True,capture_output=True).stdout)
 if previous['schema']!='cwr_selected_competitor_index_v9':raise ValueError('Previous index differs')
 base='hbq-loop-aware-coherence-roc-20261214/';a=load(root,base+'confidence-posthoc-v2.json',AGG);b=load(root,base+'confidence-recount-v1.json',RECOUNT)
 if b['aggregate_sha256']!='819bd847c222b23bd3f7de9cd43f45fdd23f6a500cd3f34926e289712d9ad0bb':raise ValueError('Recount binding differs')
 for pop,v in a['populations'].items():
  before=previous['roc_followup'][pop];r=b['populations'][pop];counts=v['counts'];n=counts['strict_pairs']
  if (v['cases'],v['contexts'])!=(48,8) or n!=before['direct_comparison']['counts']['strict_pairs']:raise ValueError('Sample differs')
  for method in ('canonical','projection','direct'):
   if sum(counts.get(method+'_'+x,0) for x in ('correct','ties','wrong'))!=n or abs(v['equal_context_credit'][method]-float(Fraction(r['credits'][method])))>1e-12:raise ValueError('Pair partition or credit differs')
  if r['resolved']['resolved_correct']+r['resolved']['resolved_wrong']!=v['order_changes']['canonical_tie_resolved']:raise ValueError('Tie resolutions differ')
 out={'schema':'cwr_selected_competitor_index_v10','base_index_v9':previous,'additional_sources':{'confidence':{'path':base+'confidence-posthoc-v2.json','sha256':AGG},'recount':{'path':base+'confidence-recount-v1.json','sha256':RECOUNT}},'roc_confidence_posthoc':a['populations'],'scope':'Selected matched development comparisons; not a pooled or complete benchmark.','limits':a['limitations']}
 sys.stdout.buffer.write((json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
if __name__=='__main__':main()
