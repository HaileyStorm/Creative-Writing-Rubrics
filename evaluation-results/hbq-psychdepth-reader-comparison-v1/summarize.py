"""Extract public aggregate fields from two hash-bound local research records."""
import argparse, hashlib, json
from pathlib import Path

PINS={'primary':'179325e9388bc9b745d6945bb83779e436beb91dee05f4f81d0ff9f26f03541d',
      'controls':'1259ae717be6af491430a90d83a5f7881bd1e5f065b994ba65aa6e10cf460d15'}
def ratio(x):return x['numerator']/x['denominator']
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in PINS:p.add_argument('--'+name,required=True)
    p.add_argument('--direction')
    args=p.parse_args();data={}
    for name,expected in PINS.items():
        raw=Path(getattr(args,name)).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError(name+' hash differs')
        data[name]=json.loads(raw)
    a,c=data['primary'],data['controls'];q=a['primary']['primary']
    if (a['denominators']['stories']!=61 or a['denominators']['pair_reader_slots']!=790
            or sum(x['common_known'] for x in q['counts'])!=600
            or c['completed_stories']!=51 or c['reader_slots']!=550):
        raise ValueError('Unexpected cohort accounting')
    out={'planned':a['denominators'],'available_common_pair_reader_slots':600,
         'available_equal_premise_pds_minus_cwr':ratio(q['conditional_equal_group_point']),
         'planned_panel_completion_bounds':[ratio(q['lower']),ratio(q['upper'])],
         'control_stories':c['completed_stories'],'control_pairs':c['same_premise_pairs'],
         'control_reader_slots':c['reader_slots'],'methods':c['methods']}
    if args.direction:
        raw=Path(args.direction).read_bytes()
        if hashlib.sha256(raw).hexdigest()!='76a24d0d8cce3f50537988709bac18185d259eafc3307c551253e38437001d6a':
            raise ValueError('direction hash differs')
        x=json.loads(raw)
        if x['stories']!=51 or x['within_premise_pairs']!=110:raise ValueError('Unexpected direction cohort')
        out['prediction_direction']={k:x[k] for k in ('length_pds_spearman','buckets','credit')}
    print(json.dumps(out,sort_keys=True,indent=2,allow_nan=False))
if __name__=='__main__':main()
