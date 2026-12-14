"""Extend the published comparison index with recent matched aggregates."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SOURCES = {
 'ttcw_pairs':'competitor-interim-20261214/ttcw_matched_direct.json',
 'idest_prospective':'competitor-interim-20261214/idest_prospective_aggregate.json',
 'idest_absolute':'competitor-interim-20261214/idest_absolute_scale.json',
 'psychdepth_fixed':'competitor-interim-20261214/psychdepth_fixed_summary.json',
 'poetry_imagery':'hbq-poetry-reader-alignment-v1/image-domain-development-v1/imagery_aggregate.json',
}
def load(root,path):
 raw=(root/path).read_bytes()
 return {'source':path,'sha256':hashlib.sha256(raw).hexdigest(),'values':json.loads(raw)}
def enc(x):return {'exact':str(x),'decimal':float(x)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--evaluation-root',type=Path,required=True);root=p.parse_args().evaluation_root.resolve()
 previous=json.loads(subprocess.run([sys.executable,str(root/'competitor-interim-20261214/benchmark_index_v4.py'),'--evaluation-root',str(root)],check=True,capture_output=True).stdout)
 if previous['schema']!='cwr_selected_competitor_index_v4':raise ValueError('Prior index changed')
 src={k:load(root,v) for k,v in SOURCES.items()}
 t=src['ttcw_pairs']['values'];i=src['idest_prospective']['values'];a=src['idest_absolute']['values'];q=src['psychdepth_fixed']['values'];po=src['poetry_imagery']['values']
 if (t['selected_works'],t['comparable_pairs'],t['direct_orders'])!=(28,22,44):raise ValueError('TTCW scope differs')
 tc={k:Fraction(v['exact']) for k,v in t['credit'].items()}
 if tc['hbq']!=Fraction(10,11) or tc['direct']!=Fraction(10,11):raise ValueError('TTCW values differ')
 groups=i['per_language']; methods=('canonical','confidence_projection','direct','inverse_words')
 if len(groups)!=6 or sum(g['possible_pairs'] for g in groups.values())!=85 or any(g['reference_ties']!=0 for g in groups.values()):raise ValueError('IDEST scope differs')
 ic={}
 for method in methods:
  vals=[]
  for g in groups.values():
   c=g['methods'][method];n=g['possible_pairs'];m=c.get('match',0);o=c.get('opposite',0);z=c.get('tie',0)
   if m+o+z!=n:raise ValueError('IDEST group counts differ')
   vals.append(Fraction(2*m+z,2*n))
  ic[method]=sum(vals,Fraction())/len(vals)
  if abs(float(ic[method])-i['equal_language_credit'][method])>1e-12:raise ValueError('IDEST credit differs')
 if i['planned_cases']!=36 or i['completed_cases']!=35 or i['planned_within_language_pairs']!=90:raise ValueError('IDEST availability differs')
 ac={k:Fraction(v['exact']) for k,v in a['equal_language_mean_absolute_error'].items()}
 qc={k:Fraction(v['exact']) for k,v in q['equal_premise_credit'].items()}
 if (q['analyzed_stories'],q['within_premise_pairs'],q['reader_pair_slots'])!=(51,110,550):raise ValueError('PsychDepth scope differs')
 def poetry_credit(count):
  n=sum(count[k] for k in ('agrees','opposes','model_tie','human_mean_tie'))
  if n!=55:raise ValueError('Poetry scope differs')
  x=Fraction(2*count['agrees']+count['model_tie']+count['human_mean_tie'],2*n)
  if abs(float(x)-count['half_tie_credit'])>1e-12:raise ValueError('Poetry credit differs')
  return x
 pc={k:poetry_credit(v) for k,v in po['imagery_reference'].items()}
 if (po['scored'],po['planned'],po['projection_unique_scores'])!=(11,12,11):raise ValueError('Poetry availability differs')
 rows={'ttcw_matched_pairs':{'planned_works':36,'cases':28,'pairs':22,'credits':{k:enc(v) for k,v in tc.items()}},
       'idest_prospective':{'planned_cases':36,'cases':35,'planned_pairs':90,'pairs':85,'credits':{k:enc(v) for k,v in ic.items()}},
       'idest_absolute_posthoc':{'cases':35,'mean_absolute_error':{k:enc(v) for k,v in ac.items()}},
       'psychdepth_confidence_posthoc':{'cases':51,'pairs':110,'reader_pair_slots':550,'credits':{k:enc(v) for k,v in qc.items()}},
       'poetry_imagery_posthoc':{'planned_cases':12,'cases':11,'pairs':55,'credits':{k:enc(v) for k,v in pc.items()}}}
 out={'schema':'cwr_selected_competitor_index_v5','base_index_v4':previous,'additional_sources':src,'recomputed_rows':rows,'scope':'Selected matched development and within-source prospective comparisons; not a pooled leaderboard or complete benchmark.','limits':'Hashes bind published aggregate bytes. Source reports retain constructs, exposure, missingness and dependency limits; these are not independent confirmations.'}
 sys.stdout.buffer.write((json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
if __name__=='__main__':main()
