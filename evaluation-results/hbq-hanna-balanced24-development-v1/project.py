"""Create an aggregate-only projection of three retained HANNA summaries.

Usage: python project.py PRIVATE_STUDY_ROOT NEW_OUTPUT.json
Does not open stories, model responses, or individual reference values.
"""
import hashlib,json,sys
from fractions import Fraction
from pathlib import Path
PINS={
 'primary':('hanna-balanced24-reference-analysis-20261201/analysis-run-01/aggregate.json','c21a1aacac7e79c36a1868fab19b944717f1deed15de6d6fe970c01c7ae0b8fb'),
 'fixed':('hanna-balanced24-fixed-three-20261202/analysis-run-01/aggregate.json','0d58e3381e2020bfd864e47e629d9f31bd028f9c2be70d8d27a8e8a3d31a6a48'),
 'ordering':('hanna-balanced24-exploratory-20261201/analysis-run-01/aggregate.json','c177d0756c87f49c449889a9e6eb6a020716e3c5d255ee69a89f26d902b1efeb'),
}
def frac(value):return Fraction(value['numerator'],value['denominator'])
def ratio(value):return {'numerator':value.numerator,'denominator':value.denominator,'decimal':float(value)}
def main():
 if len(sys.argv)!=3:raise SystemExit('Usage: python project.py PRIVATE_STUDY_ROOT NEW_OUTPUT.json')
 root=Path(sys.argv[1]); data={}
 for name,(path,pin) in PINS.items():
  raw=(root/path).read_bytes()
  if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Aggregate hash mismatch: '+name)
  data[name]=json.loads(raw)
 a,b,c=data['primary'],data['fixed'],data['ordering']
 for x in data.values():
  if (x['groups'],x['stories'],x['terminal_manifest_sha256'],x['gate_sha256'])!=(24,48,a['terminal_manifest_sha256'],a['gate_sha256']):raise ValueError('Panel binding mismatch')
 if b['primary_aggregate_sha256']!=PINS['primary'][1]:raise ValueError('Fixed control binding mismatch')
 baseline=frac(a['baseline_mean_group_mae']); child=frac(a['child20_mean_group_mae']); fixed=frac(b['fixed_three_mean_group_mae'])
 if child-baseline!=frac(a['child20_minus_baseline']) or fixed-child!=frac(b['fixed_three_minus_child20_mae']) or fixed-baseline!=frac(b['fixed_three_minus_baseline_mae']):raise ValueError('Arithmetic mismatch')
 o=c['pair_order_equal_six_dimension_story_mean']
 if o['group_denominator']!=24 or o['human_strict_pairs']!=24:raise ValueError('Pair denominator mismatch')
 result={'schema':'hanna_balanced24_development_public_v1','design':{'prompt_groups':24,'stories':48,'model_cells':96,'dimensions':6,'reference_mean_slots_per_arm':288,'excluded_original_first_group':True,'weights':'equal dimensions, stories within group, and groups'},'mean_absolute_error':{'baseline':ratio(baseline),'child20':ratio(child),'constant_3':ratio(fixed),'child20_minus_baseline':ratio(child-baseline),'constant_3_minus_child20':ratio(fixed-child)},'child20_group_mae_wins_ties_losses':a['paired_group_child20_wins_ties_losses'],'posthoc_pair_ordering':{'reference_strict_pairs':24,'baseline':{k:o['arms']['0'][k] for k in ['agree','reverse','model_tie_on_human_strict']},'child20':{k:o['arms']['1'][k] for k in ['agree','reverse','model_tie_on_human_strict']}},'source_aggregate_sha256':{k:v[1] for k,v in PINS.items()},'limitations':'Exposure-uncertain amended development panel; not the failed original primary or independent confirmation. Fixed three is a post-hoc constant, not a judge. Stored means retain original float rounding. Repeated stories, prompt groups, dimensions and annotators are dependent. No provider authenticity, physical send count, improvement in ranking or promotion is established.'}
 with Path(sys.argv[2]).open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
if __name__=='__main__':main()
