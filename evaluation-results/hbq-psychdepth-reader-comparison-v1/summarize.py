"""Extract public aggregate fields from two hash-bound local research records."""
import argparse, hashlib, json
from pathlib import Path

PINS={'primary':'179325e9388bc9b745d6945bb83779e436beb91dee05f4f81d0ff9f26f03541d',
      'controls':'1259ae717be6af491430a90d83a5f7881bd1e5f065b994ba65aa6e10cf460d15'}
def ratio(x):return x['numerator']/x['denominator']
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in PINS:p.add_argument('--'+name,required=True)
    p.add_argument('--premise-bootstrap')
    p.add_argument('--direction')
    p.add_argument('--scalar-diagnostics')
    p.add_argument('--ranking-disagreement')
    p.add_argument('--premise-nontie')
    p.add_argument('--common-bank')
    p.add_argument('--evidence-census')
    p.add_argument('--quote-sensitivity')
    p.add_argument('--quote-order')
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
    if args.premise_bootstrap:
        raw=Path(args.premise_bootstrap).read_bytes()
        if hashlib.sha256(raw).hexdigest()!='9de46720c3be07a2e67744d69f1456749f8332cfe655371dad87c2b1e0aef6a2':
            raise ValueError('Premise bootstrap hash differs')
        x=json.loads(raw)
        if (x['matched_stories'],x['premises'],x['pairs'],x['reader_slots'])!=(53,10,120,600):
            raise ValueError('Unexpected bootstrap cohort')
        out['premise_bootstrap_conditional']={k:x[k] for k in ('observed_equal_premise_contrast_pds_minus_cwr','percentile_interval_2_5_97_5','ordered_bootstrap_samples')}
    if args.direction:
        raw=Path(args.direction).read_bytes()
        if hashlib.sha256(raw).hexdigest()!='76a24d0d8cce3f50537988709bac18185d259eafc3307c551253e38437001d6a':
            raise ValueError('direction hash differs')
        x=json.loads(raw)
        if x['stories']!=51 or x['within_premise_pairs']!=110:raise ValueError('Unexpected direction cohort')
        out['prediction_direction']={k:x[k] for k in ('length_pds_spearman','buckets','credit')}
    if args.common_bank:
        raw=Path(args.common_bank).read_bytes()
        if hashlib.sha256(raw).hexdigest()!='3b29a4f808c7b3042d53f62fb9d98b901a0748d31fd6d2e38564ada6e0a461b9':
            raise ValueError('Common-bank sensitivity hash differs')
        x=json.loads(raw)
        if x['stories']!=51 or x['same_premise_pairs']!=110:raise ValueError('Unexpected common-bank cohort')
        out['common_bank']={k:x[k] for k in ('stories','same_premise_pairs','domains','globally_assessed_positive_criteria','same_premise_order_comparison_to_canonical_final','equal_premise_reader_credit')}
    if args.ranking_disagreement:
        raw=Path(args.ranking_disagreement).read_bytes()
        if hashlib.sha256(raw).hexdigest()!='6207f472d00637965f09fc8f5fb9c0cdf389c62cbf842f494afa2cc655c611ab':
            raise ValueError('Ranking disagreement hash differs')
        x=json.loads(raw)
        if x['stories']!=51 or x['same_premise_pairs']!=110:raise ValueError('Unexpected ranking cohort')
        out['ranking_disagreement']={k:x[k] for k in ('stories','same_premise_pairs','readers','equal_premise_credit','buckets')}
        included=[x['buckets'][name] for name in ('same_direction','opposite_direction')]
        slots=sum(b['reader_slots'] for b in included);ties=sum(b['reader_tied_slots'] for b in included)
        def strict_agreements(arm):
            units=0
            for b in included:
                value=b[arm+'_credit']*b['reader_slots']*2; rounded=round(value)
                if abs(value-rounded)>1e-8:raise ValueError('Non-reconstructible pair credit')
                units+=rounded
            if (units-ties)%2:raise ValueError('Non-integral strict agreement')
            return (units-ties)//2
        if (sum(b['pairs'] for b in included),slots,ties)!=(79,395,24):raise ValueError('Unexpected non-tie accounting')
        cwr,pds=(strict_agreements(arm) for arm in ('cwr','pds'))
        out['strict_nontie_sensitivity']={'pairs':79,'reader_slots':slots-ties,
            'cwr_agreements':cwr,'pds_agreements':pds,
            'cwr_rate':cwr/(slots-ties),'pds_rate':pds/(slots-ties)}
    if args.premise_nontie:
        raw=Path(args.premise_nontie).read_bytes()
        if hashlib.sha256(raw).hexdigest()!='66cc0897e669cc816efb93f887464eaac1d427fd182efe7c01f6ea735e7052fb':
            raise ValueError('Premise non-tie sensitivity hash differs')
        x=json.loads(raw)
        if (x['stories'],x['premises'],x['strict_reader_slots'])!=(51,10,371):
            raise ValueError('Unexpected premise sensitivity cohort')
        out['premise_nontie_sensitivity']=x
    if args.scalar_diagnostics:
        raw=Path(args.scalar_diagnostics).read_bytes()
        if hashlib.sha256(raw).hexdigest()!='ed61cf1c8bd8cb922083a026a9e06b4cfe0dd165531957dab1706308cefdbc0a':
            raise ValueError('Scalar diagnostics hash differs')
        x=json.loads(raw)
        if x['selected_stories']!=51 or x['within_premise_pairs']!=110:
            raise ValueError('Unexpected scalar cohort')
        out['scalar_diagnostics']={k:x[k] for k in ('selected_stories','within_premise_pairs','arms')}
    paths=(args.evidence_census,args.quote_sensitivity,args.quote_order)
    if any(paths):
        if not all(paths):raise ValueError('Supply all three normalization records')
        pins=('8fa3c0ce5bebfa0ff7624fbcc34b41a014c643eb779aa97a88d86ae75d1b9f69',
              'eb5bfb494f21b20c5b62dd0651ae95371ce8c8a893d0c37c8045ffb0d3019384',
              '9b44b798201c866b07f3154ac9b4cdf92e906c22fd47e892465d329cf97f52b0')
        records=[]
        for path,expected in zip(paths,pins):
            raw=Path(path).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('Normalization record hash differs')
            records.append(json.loads(raw))
        census,sensitivity,order=records
        if (census['counts']['cases']!=51 or sensitivity['planned_cases']!=51
                or order['cases']!=51 or order['source_pins']['prior_sensitivity_sha256']!=pins[1]):
            raise ValueError('Unexpected normalization cohort or binding')
        out['normalization_sensitivity']={
            'cases':51,'quote_to_summary_repairs':census['counts']['quote_to_summary_repairs'],
            'affected_cases':sensitivity['affected_cases'],'directions':sensitivity['directions'],
            'all_pairs':order['all_pairs'],'same_premise_pairs':order['same_premise_pairs']}
    print(json.dumps(out,sort_keys=True,indent=2,allow_nan=False))
if __name__=='__main__':main()
