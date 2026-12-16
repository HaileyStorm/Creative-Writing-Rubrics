"""Project economy and prior comparisons without exposing individual passages."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('economy_aggregate',type=Path)
parser.add_argument('economy_predictions',type=Path)
parser.add_argument('prior_summary',type=Path)
parser.add_argument('--aggregate-sha256',required=True)
parser.add_argument('--prediction-sha256',required=True)
args=parser.parse_args()

def read(path,expected):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=expected:raise ValueError('changed input '+path.name)
    return json.loads(raw)

current=read(args.economy_aggregate,args.aggregate_sha256)
pred=read(args.economy_predictions,args.prediction_sha256)
previous=read(args.prior_summary,'caa8ce1296ee5374ac0234ca7ee50c73cc166faf6a6756a78cbc6c0c000a5b49')
if (current['policy']!='refrain_economy_analysis_v1' or current['run_status']!='completed'
        or current['completed_cases']!=6 or pred['completed_cases']!=6
        or current['prediction_sha256']!=args.prediction_sha256
        or pred['plan_sha256']!=current['plan_sha256']):
    raise ValueError('incomplete or mismatched study')
if previous['policy']!='refrain_loop_public_summary_v1' or previous['completed_cases']!=6:
    raise ValueError('prior comparison differs')
scores=[row['cwr']['canonical'] for row in pred['rows']]
available=[Fraction(str(score)) for score in scores if score is not None]
output={'policy':'refrain_economy_public_summary_v1','planned_pairs':3,'completed_cases':6,
        'economy_score_comparisons':current['score_comparisons'],
        'economy_transitions':current['transition_counts'],
        'economy_coverage':{'available':len(available),'planned':6,
            'at_maximum':sum(x==100 for x in available),
            'upper_ten_percent':sum(x>=90 for x in available)},
        'earlier_comparisons':previous['comparisons'],
        'earlier_lexical_controls':previous['lexical_controls'],
        'economy_plan_sha256':current['plan_sha256'],
        'economy_aggregate_sha256':args.aggregate_sha256,
        'economy_predictions_sha256':args.prediction_sha256,
        'prior_summary_sha256':'caa8ce1296ee5374ac0234ca7ee50c73cc166faf6a6756a78cbc6c0c000a5b49',
        'limitations':current['limits']}
print(json.dumps(output,sort_keys=True,indent=2,allow_nan=False))
