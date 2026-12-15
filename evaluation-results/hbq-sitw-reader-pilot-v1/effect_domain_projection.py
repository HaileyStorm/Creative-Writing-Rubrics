"""Project the pre-specified CWR effect domain from an admitted scored report."""
import argparse, hashlib, json, math
from fractions import Fraction
from pathlib import Path
BUNDLE_SHA='6ee6d26974197f7ec0af8646376ff14c4df38001339de3d0e36afc8b48e6deda'
def project(report,bundle,expected_bundle):
    if report.get('bundle_id')!=expected_bundle or report.get('status')!='SCORED' or report.get('hard_gate_status')!='VALID':raise ValueError('Report not eligible')
    expected=[q['question']['id'] for q in bundle['domain_questions'] if q['domain_id']=='effect']
    if len(expected)!=13 or len(set(expected))!=13:raise ValueError('Compiled question inventory differs')
    domains=[d for d in report['domains'] if d['domain_id']=='effect']
    if len(domains)!=1:raise ValueError('Effect domain missing or repeated')
    d=domains[0]; ids=[q['question_id'] for q in d['questions']]
    if len(ids)!=13 or set(ids)!=set(expected):raise ValueError('Report question inventory differs')
    value,nominal=d['score']['observed'],d['nominal_points']
    if type(value) not in (int,float) or not math.isfinite(value) or type(nominal) not in (int,float) or not math.isfinite(nominal) or nominal!=10 or not 0<=value<=nominal:raise ValueError('Effect score unavailable or invalid')
    ratio=Fraction(str(value))/Fraction(str(nominal))
    return {'policy':'effect_domain_observed_nominal_v1','projection':float(ratio),'projection_fraction':str(ratio),'question_count':13,'nominal_points':nominal}
def main():
    p=argparse.ArgumentParser();p.add_argument('--score',type=Path,required=True);p.add_argument('--compiled',type=Path,required=True);p.add_argument('--expected-bundle',required=True);a=p.parse_args()
    raw=a.compiled.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=BUNDLE_SHA:raise ValueError('Compiled bundle mismatch')
    report_raw=a.score.read_bytes(); result=project(json.loads(report_raw),json.loads(raw),a.expected_bundle)
    result['score_sha256']=hashlib.sha256(report_raw).hexdigest();print(json.dumps(result,sort_keys=True,allow_nan=False))
if __name__=='__main__':main()
