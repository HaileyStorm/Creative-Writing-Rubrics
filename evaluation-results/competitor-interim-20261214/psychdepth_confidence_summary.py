"""Project an independently reviewed private PsychDepth aggregate for publication."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

PIN = '739811eb8446fd62dd0b44f64a629267feb928212e476d768b3e1d3ab7400351'
def main():
    p=argparse.ArgumentParser();p.add_argument('aggregate',type=Path);a=p.parse_args()
    raw=a.aggregate.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN: raise ValueError('Aggregate changed')
    source=json.loads(raw);values={k:Fraction(v) for k,v in source['equal_premise_credit']['exact'].items()}
    if (source['scope_stories'],source['within_premise_pairs'],source['reader_pair_slots'])!=(51,110,550):
        raise ValueError('Cohort differs')
    if values != {'canonical':Fraction(1637,3000),'projection':Fraction(1609,3000),
                  'adapted_pds':Fraction(603,1000),'word_count':Fraction(1783,3000)}:
        raise ValueError('Credits differ')
    result={'policy':'psychdepth_confidence_public_summary_v1','source_aggregate_sha256':PIN,
      'planned_stories':61,'analyzed_stories':51,'reader_count':5,'premises':10,
      'within_premise_pairs':110,'reader_pair_slots':550,
      'equal_premise_credit':{k:{'exact':str(v),'decimal':float(v)} for k,v in values.items()},
      'projection_minus_canonical':{'exact':str(values['projection']-values['canonical']),
                                   'decimal':float(values['projection']-values['canonical'])},
      'projection_vs_canonical_order':source['projection_vs_canonical_order'],
      'prediction_pair_ties':source['model_pair_ties'],
      'leave_one_premise_out_difference':source['projection_minus_canonical_leave_one_premise_out'],
      'scope':'Post-hoc scorer-only replay of saved full-rubric judgments and previously opened readers; no new votes.',
      'limits':['Five repeated readers and ten premises are dependent; subset is selected and previously exposed.',
                'Confidence is not established as a calibrated probability; fixed penalties and original applicability remain.',
                'PDS is closer to the reference instrument; potential encoding differences and unavailable cases limit interpretation.',
                'A negative diagnostic does not establish that all confidence methods fail or support promotion.']}
    sys.stdout.buffer.write((json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
if __name__=='__main__':main()
