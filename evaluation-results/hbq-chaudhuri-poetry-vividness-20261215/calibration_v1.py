"""Post-hoc scale comparison of frozen direct-vividness outputs and reader means."""
import argparse, hashlib, json, random, statistics
from fractions import Fraction
from pathlib import Path

PRED='2ac0e25e51f05994005514d7ded8e1caf28eccfa448f5a5d439813f9a1a47e47'
REF='820644d012289f40cf6179aa2771c97a81e42aa37e5aafbe57f51afa9a68e208'
def load(p, expected):
 raw=p.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=expected: raise ValueError('Source hash mismatch')
 return json.loads(raw)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--predictions',type=Path,required=True);ap.add_argument('--reference',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 pred=load(a.predictions,PRED);ref=load(a.reference,REF)
 if ref.get('prediction_sha256')!=PRED: raise ValueError('Reference bound to other prediction')
 prows=pred['rows'];rrows=ref['rows'];pi={x['ordinal']:x for x in prows};ri={x['ordinal']:x for x in rrows}
 if len(prows)!=25 or len(rrows)!=25 or set(pi)!=set(range(1,26)) or set(ri)!=set(pi): raise ValueError('Unexpected or duplicate item identity')
 rows=[]
 for k in sorted(pi):
  c=Fraction(str(pi[k]['cwr']['canonical']));d=pi[k]['direct'];h=Fraction(ri[k]['vividness_mean'])
  if type(d)!=int or not 1<=d<=7 or not 0<=c<=100 or not 1<=h<=7:raise ValueError('Unexpected scale or missing value')
  rows.append((h,Fraction(d),1+6*c/100,Fraction(4)))
 def summarize(index):
  errors=[row[index]-row[0] for row in rows]
  return {'n':len(errors),'mean_error':float(sum(errors)/len(errors)),'mean_absolute_error':float(sum(map(abs,errors))/len(errors)),'root_mean_square_error':(sum(float(x*x) for x in errors)/len(errors))**0.5,'exact_agreement_with_reader_mean':sum(x==0 for x in errors)}
 methods={'direct':summarize(1),'cwr_linear_0_100_to_1_7':summarize(2),'fixed_midpoint_4':summarize(3)}
 rng=random.Random(20261216);samples=[]
 for _ in range(2000):
  chosen=[rows[rng.randrange(len(rows))] for _ in rows]
  samples.append(float(sum(abs(x[1]-x[0])-abs(x[3]-x[0]) for x in chosen)/len(chosen)))
 samples.sort();out={'policy':'chaudhuri_poetry_posthoc_scale_comparison_v1','prediction_sha256':PRED,'reference_sha256':REF,'planned':25,'matched':len(rows),'methods':methods,'direct_minus_fixed_midpoint_mae':methods['direct']['mean_absolute_error']-methods['fixed_midpoint_4']['mean_absolute_error'],'conditional_poem_bootstrap_direct_minus_midpoint_mae_95':[samples[49],samples[1949]],'limitations':['Post-hoc, exposed development data; not independent validation or evidence of individual-reader calibration.','Reader means share participants and differ from separate title-bearing model evaluations.','CWR linear 0–100 to 1–7 mapping is an arbitrary descriptive rescaling, not a claimed calibrated scale.','Poem bootstrap conditions on the observed reader means.'],'individual_values_output':False}
 raw=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with a.output.open('xb') as f:f.write(raw)
 print(json.dumps(out,indent=2,sort_keys=True));print('aggregate_sha256',hashlib.sha256(raw).hexdigest())
if __name__=='__main__':main()
