"""Project the retained TTCW pair-comparison aggregate without source records."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
PIN='5b388c3b7dec80958e0310684226ecc4507b6e2e8cdde781bf1a4c2c2a96723d'
def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);args=p.parse_args()
 raw=args.source.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=PIN: raise ValueError('Source changed')
 d=json.loads(raw);r=d['result'];n=r['same_primary_informative_pairs']
 if (d['selected_works'],d['represented_source_plot_groups'],d['pair_bearing_plot_groups'],n,r['observed_orders'],r['human_tied_pairs'])!=(28,12,10,22,44,0):raise ValueError('Unexpected cohort')
 values={'direct':Fraction(*r['direct_credit_exact'])/n}
 for key in ('hbq','ttcw14','holistic','compact','oregon'):
  c=r['comparisons'][key]
  if c['same_informative_pairs']!=n:raise ValueError('Membership differs')
  values[key]=Fraction(*c['scalar_credit_exact'])/n
 if values!={'direct':Fraction(10,11),'hbq':Fraction(10,11),'ttcw14':Fraction(31,44),'holistic':Fraction(6,11),'compact':Fraction(1,2),'oregon':Fraction(25,44)}:raise ValueError('Unexpected credit')
 out={'policy':'ttcw_matched_direct_public_summary_v1','source_sha256':PIN,'planned_works':36,'selected_works':28,'represented_plots':12,'pair_bearing_plots':10,'comparable_pairs':n,'direct_orders':44,'order_reversals':r['order_consensus_categories']['strict_opposite'],'credit':{k:{'exact':str(v),'decimal':float(v)} for k,v in values.items()},'direct_vs_cwr_better_tied_worse':r['comparisons']['hbq']['direct_better_tied_worse'],'limits':'Retrospective availability-selected development data; expert binary-criterion means, not direct human preferences. Shared plots and assessors, missing cases, and two order reversals limit inference. Equal aggregate credit does not imply identical errors. No independent confirmation or promotion.'}
 sys.stdout.buffer.write((json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
if __name__=='__main__':main()
