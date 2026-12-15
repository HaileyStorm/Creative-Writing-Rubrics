"""Add the frozen ROC coherence follow-up to the source-bound index."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

AGG='0a03081ff8c53ffb90598812a93eb13e4145451a5ae229663a5d19e239c9c77b'
RECOUNT='79e1e2a5806cb730963aced084f81082e5bfc8c62320f4c10d7770566cafb655'
def load(root,path,pin):
 raw=(root/path).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Aggregate source changed')
 return json.loads(raw)
def main():
 p=argparse.ArgumentParser();p.add_argument('--evaluation-root',type=Path,required=True);root=p.parse_args().evaluation_root.resolve()
 previous=json.loads(subprocess.run([sys.executable,str(root/'competitor-interim-20261214/benchmark_index_v8.py'),'--evaluation-root',str(root)],check=True,capture_output=True).stdout)
 if previous['schema']!='cwr_selected_competitor_index_v8':raise ValueError('Earlier index differs')
 directory='hbq-loop-aware-coherence-roc-20261214/'
 a=load(root,directory+'aggregate-v1.json',AGG);b=load(root,directory+'independent-recount-v1.json',RECOUNT)
 if b['aggregate_sha256']!=AGG or set(a['populations'])!={'crowdsource','inhouse'}:raise ValueError('Recount binding differs')
 result={}
 for pop,v in a['populations'].items():
  n=v['direct_comparison']['counts'];c=v['canonical_subset_comparison']['counts'];r=b['populations'][pop]
  if (v['direct_common_cases'],v['canonical_common_cases'],v['planned_pairs'])!=(48,48,120):raise ValueError('Coverage differs')
  if (n['strict_pairs'],n['reference_ties'])!=(r['strict_pairs'],r['reference_ties']) or n['strict_pairs']+n['reference_ties']!=120:raise ValueError('Reference partition differs')
  for method in ('candidate','baseline','shorter','lower_repetition'):
   if sum(n.get(method+'_'+suffix,0) for suffix in ('correct','ties','wrong'))!=n['strict_pairs']:raise ValueError('Prediction partition differs')
   if abs(v['direct_comparison']['equal_context_credit'][method]-float(Fraction(r['main'][method])))>1e-12:raise ValueError('Recount credit differs')
  for method in ('canonical','candidate','baseline'):
   if sum(c.get(method+'_'+suffix,0) for suffix in ('correct','ties','wrong'))!=n['strict_pairs'] or abs(v['canonical_subset_comparison']['equal_context_credit'][method]-float(Fraction(r['canonical'][method])))>1e-12:raise ValueError('Canonical comparison differs')
  if v['practical_screen']!=r['practical_screen']:raise ValueError('Screen differs')
  result[pop]=v
 out={'schema':'cwr_selected_competitor_index_v9','base_index_v8':previous,'additional_sources':{'roc_aggregate':{'path':directory+'aggregate-v1.json','sha256':AGG},'roc_recount':{'path':directory+'independent-recount-v1.json','sha256':RECOUNT}},'roc_followup':result,'scope':'Selected within-study comparisons, not a pooled or complete benchmark.','limits':a['limitations']+[a['reference_note']]}
 sys.stdout.buffer.write((json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
if __name__=='__main__':main()
