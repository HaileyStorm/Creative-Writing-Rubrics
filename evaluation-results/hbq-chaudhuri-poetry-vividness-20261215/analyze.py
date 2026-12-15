"""Analyze frozen predictions against the subsequently projected reader means."""
import argparse, hashlib, itertools, json, random
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def load(path,expected):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('Changed input')
    return json.loads(raw)
def f(x):return None if x is None else Fraction(str(x))
def pair_stats(rows,key):
    counts=Counter()
    for a,b in itertools.combinations(rows,2):
        if a['human']==b['human']:counts['reference_ties']+=1;continue
        d=(a[key]>b[key])-(a[key]<b[key]);h=(a['human']>b['human'])-(a['human']<b['human'])
        counts['ties' if d==0 else 'agree' if d==h else 'opposite']+=1
    n=sum(counts[k] for k in ('agree','ties','opposite'))
    return {'strict_pairs':n,'reference_ties':counts['reference_ties'],'agree':counts['agree'],
            'ties':counts['ties'],'opposite':counts['opposite'],
            'credit':float(Fraction(2*counts['agree']+counts['ties'],2*n)) if n else None}
def distribution(values,low=None,high=None):
    if not values:return {'available':0}
    result={'available':len(values),'minimum':float(min(values)),'maximum':float(max(values)),
            'distinct_values':len(set(values))}
    if low is not None:
        lo,hi=Fraction(low),Fraction(high);span=hi-lo
        result.update({'floor':sum(v==lo for v in values),'ceiling':sum(v==hi for v in values),
                       'near_floor':sum(v<=lo+span/10 for v in values),
                       'near_ceiling':sum(v>=hi-span/10 for v in values)})
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument('--prediction-sha256',required=True);p.add_argument('--reference-sha256',required=True);p.add_argument('--lexical-sha256',required=True);a=p.parse_args()
    pred=load(ROOT/'predictions-v2.private.json',a.prediction_sha256)
    ref=load(ROOT/'reference-v1.private.json',a.reference_sha256)
    lexical=load(ROOT/'lexical-baseline-v1.private.json',a.lexical_sha256)
    if ref.get('prediction_sha256')!=a.prediction_sha256 or len(pred['rows'])!=25 or len(ref['rows'])!=25:raise ValueError('Freeze/reference mismatch')
    references={r['ordinal']:r for r in ref['rows']}
    lexrows={r['ordinal']:r for r in lexical.get('rows',[])}
    if (lexical.get('policy')!='chaudhuri_source_lexical_baselines_v1' or lexical.get('plan_sha256')!=pred.get('plan_sha256')
            or len(lexical['rows'])!=25 or set(lexrows)!=set(range(1,26))
            or set(references)!=set(range(1,26)) or {r['ordinal'] for r in pred['rows']}!=set(references)):
        raise ValueError('Item mapping mismatch')
    allrows=[]
    for r in pred['rows']:
        h=references[r['ordinal']]['vividness_mean'];c=f(r['cwr']['canonical']);d=f(r['direct']);w=f(r['words'])
        if c is not None and not 0<=c<=100:raise ValueError('CWR score out of range')
        if d is not None and (d.denominator!=1 or not 1<=d<=7):raise ValueError('Direct score out of range')
        if w is None or w<=0:raise ValueError('Invalid length')
        ld=f(lexrows[r['ordinal']]['source_ld']);dsi=f(lexrows[r['ordinal']]['source_dsi'])
        if ld is None or dsi is None or not 0<=ld<=1 or not 0<=dsi<=1:raise ValueError('Invalid source baseline')
        allrows.append({'human':f(h),'canonical':c,'direct':d,'words':w,'source_ld':ld,'source_dsi':dsi,'coverage':f(r['cwr']['coverage'])})
    matched=[r for r in allrows if all(r[k] is not None for k in ('human','canonical','direct','words','source_ld','source_dsi'))]
    methods={k:pair_stats(matched,k) for k in ('canonical','direct','words','source_ld','source_dsi')}
    distributions={}
    for key,bounds in [('canonical',(0,100)),('direct',(1,7)),('words',(None,None)),('source_ld',(None,None)),('source_dsi',(None,None))]:
        distributions[key]={'all_available':distribution([r[key] for r in allrows if r[key] is not None],*bounds),
                            'matched':distribution([r[key] for r in matched],*bounds)}
    pstats=methods['canonical'];dstats=methods['direct'];wstats=methods['words'];n=pstats['strict_pairs']
    if any(methods[k]['strict_pairs']!=n for k in methods):raise ValueError('Unmatched pair denominator')
    dc=dw=None
    if n:
        def credits(s):return Fraction(2*s['agree']+s['ties'],2*n)
        dc=credits(dstats)-credits(pstats);dw=credits(dstats)-credits(wstats)
    available=len(matched)>=20 and n>=100
    screen='not_evaluated' if not available else 'passed' if dc>=Fraction(1,20) and dw>=0 else 'failed'
    rng=random.Random(20261215);boot=[]
    for _ in range(2000):
        sample=[matched[rng.randrange(len(matched))] for _ in matched] if matched else []
        a1=pair_stats(sample,'direct');b1=pair_stats(sample,'canonical')
        if a1['strict_pairs'] and b1['strict_pairs']:boot.append(a1['credit']-b1['credit'])
    boot.sort()
    interval=[boot[int(.025*(len(boot)-1))],boot[int(.975*(len(boot)-1))]] if boot else None
    coverage=[float(r['coverage']) for r in allrows if r['coverage'] is not None]
    result={'policy':'chaudhuri_poetry_vividness_analysis_v1','prediction_sha256':a.prediction_sha256,'lexical_sha256':a.lexical_sha256,
            'reference_sha256':a.reference_sha256,'planned_poems':25,'matched_poems':len(matched),
            'valid_rating_counts':dict(sorted(Counter(str(r['valid_singleton_ratings']) for r in ref['rows']).items())),
            'duplicated_rows_excluded':ref['duplicated_rows_excluded'],'missing_reference_keys':ref['missing_key_count'],
            'methods_common_pairs':methods,'distributions':distributions,
            'cwr_coverage_min':min(coverage) if coverage else None,'cwr_coverage_max':max(coverage) if coverage else None,
            'direct_minus_cwr':float(dc) if dc is not None else None,'direct_minus_words':float(dw) if dw is not None else None,
            'direct_minus_cwr_poem_bootstrap_95':interval,'screen':screen,
            'secondary_controls':['Source LD and DSI values were exposed before selection; higher-is-more-vivid is a descriptive assumption.'],
            'limitations':['Repeated readers and dependent pairs; resampling is conditional on poems and observed reader means.',
                           'PDF extraction does not authenticate historical presentation; model and human protocols differ.',
                           'No expert, full-rubric, causal, independent-confirmation or release claim.']}
    raw=(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with (ROOT/'analysis-v1.json').open('xb') as out:out.write(raw)
    print(json.dumps({'analysis_sha256':hashlib.sha256(raw).hexdigest(),'matched':len(matched),'strict_pairs':n,'screen':screen}))
if __name__=='__main__':main()
