"""Summarize retained prompt-cluster counts for Sigma source-model comparisons."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path

PRIVATE_SHA='a9e896ceddddab3ba9f372e75febfdce7b6adff1839a2ad39be1f3fdf208527f'
PUBLIC_SHA='d7f1661f5a991b3b104bd780990c85005185c0a9070db7db08490d0f23554c41'
MODELS=('gpt-4o','gpt-5.6-terra','gemini-2.0-flash','gemini-3.8-flash')
DIMS=('coherence','grammar','language_use')
def load(path,pin):
 raw=path.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Input hash mismatch')
 return json.loads(raw)
def enc(x):return {'exact':str(x),'decimal':float(x)}
def interval(diffs):
 values=sorted(sum((diffs[i] for i in selection),Fraction())/5 for selection in itertools.product(range(5),repeat=5))
 return {'method':'enumerated prompt-cluster percentile bootstrap','draws':len(values),
         'percentile_index_rule':'floor((n-1)*p)',
         'lower':enc(values[(len(values)-1)*25//1000]),'upper':enc(values[(len(values)-1)*975//1000])}
def main():
 p=argparse.ArgumentParser();p.add_argument('--private-analysis',type=Path,required=True);p.add_argument('--public-aggregate',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 source=load(a.private_analysis,PRIVATE_SHA); public=load(a.public_aggregate,PUBLIC_SHA)
 if (source['planned_cases'],source['completed_cases'])!=(25,25):raise ValueError('Unexpected case coverage')
 result={}
 for dimension in DIMS:
  result[dimension]={}
  for model in MODELS:
   item=source['saved_source_models_secondary'][dimension][model]
   groups=list(item['groups'].values())
   if len(groups)!=5 or item['groups_with_matched_slots']!=5 or any(g['matched_slots']!=50 for g in groups):raise ValueError('Unequal group coverage')
   totals={name:Counter() for name in ('cwr','direct','source_model')}; diffs=[]
   for group in groups:
    credits={}
    for name in totals:
     entry=group['methods'][name];n=group['matched_slots'];counts={k:entry[k] for k in ('agreement','opposition','either_tie')}
     if any(type(v) is not int or v<0 for v in counts.values()) or sum(counts.values())!=n:raise ValueError('Invalid slot partition')
     value=Fraction(2*counts['agreement']+counts['either_tie'],2*n)
     if abs(float(value)-entry['mean_credit'])>1e-12:raise ValueError('Group credit mismatch')
     totals[name].update(counts);credits[name]=value
    diffs.append(credits['cwr']-credits['source_model'])
   pub=public['saved_source_models_secondary'][dimension][model]
   if (pub['matched_slots'],pub['groups_with_matched_slots'])!=(250,5):raise ValueError('Public scope mismatch')
   methods={}
   for name,count in totals.items():
    c=Fraction(2*count['agreement']+count['either_tie'],500)
    if abs(float(c)-pub['equal_prompt_mean_credit'][name])>1e-12:raise ValueError('Public credit mismatch')
    methods[name]={'counts':dict(count),'mean_credit':enc(c)}
   delta=sum(diffs,Fraction())/5
   result[dimension][model]={'planned_cases':25,'groups':5,'matched_pair_reviewer_slots':250,
                            'methods':methods,'cwr_minus_source':enc(delta),'paired_group_bootstrap':interval(diffs)}
 out={'policy':'sigma_saved_source_models_matched_uncertainty_v1','private_source_sha256':PRIVATE_SHA,
      'public_aggregate_sha256':PUBLIC_SHA,'results':result,
      'limitations':'All five groups have 50 slots. Ties include either a reviewer or a model tie and cannot be interpreted as model ties. Groups, passages, and reviewers are selected and reused; the five-group bootstrap is descriptive, unstable, and does not establish population uncertainty. Source-model labels and inputs are not independently authenticated; cross-passage reviewer-label linkage is unverified. CWR leaves and source dimensions differ. No new model or reader judgments.'}
 raw=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with a.output.open('xb') as f:f.write(raw)
 print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'dimensions':len(result),'comparisons':sum(map(len,result.values()))}))
if __name__=='__main__':main()
