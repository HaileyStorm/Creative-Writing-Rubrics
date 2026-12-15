"""Compare counterfactual imagery ratings with saved matched development data."""
import argparse,hashlib,json,random,sys
from fractions import Fraction
from pathlib import Path
PLAN='a0f38f0a936afcbb775d6f35f6bf915e4b3e19a97ad6c6b34f65e7180ff80e35'
OLD='4166e29ade216899e7576541422f12d4de1826c1916a1af588989c57da09c4f5'
REF='c2551e3f5ad6b1de119f85aa91d4198dbd184ddda5499e7b5cc5decc66f93ff9'
MANIFEST='eb9f5856324f6b896c062c6040b3a9176dc0df2ef54e63a46efac15b549b8d69'
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p,pin):
    b=p.read_bytes()
    if sha(b)!=pin:raise ValueError('Input changed: '+p.name)
    return json.loads(b)
def sign(x):return (x>0)-(x<0)
def credit(x,h):return Fraction(1,2) if x==0 else Fraction(int(x==h))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--prediction-sha256',required=True);ap.add_argument('--study-root',type=Path,required=True);ap.add_argument('--prior-study-root',type=Path,required=True);a=ap.parse_args()
    R=a.study_root;S=a.prior_study_root
    plan=load(R/'prepared-v1/plan.json',PLAN);new=load(R/'predictions-v1.private.json',a.prediction_sha256)
    old=load(S/'predictions-combined-v1.private.json',OLD);ref=load(S/'references-combined-v1.private.json',REF);man=load(S/'prepared-v1/manifest.private.json',MANIFEST)
    if new['plan_sha256']!=PLAN or new['native_receipts_replayed']!=26 or len(new['results'])!=26 or ref['prediction_sha256']!=OLD:raise ValueError('Freeze mismatch')
    if len(plan['cases'])!=26 or any(any(x[k]!=y[k] for k in ('ordinal','old_case','old_pair')) for x,y in zip(new['results'],plan['cases'])):raise ValueError('Case binding mismatch')
    new_by={x['old_case']:x for x in new['results']}
    if len(new_by)!=26:raise ValueError('Duplicate case')
    prior={(x['kind'],x.get('case',x.get('pair')),x.get('orientation')):x for x in old['results']}
    refs={x['case']:x for x in ref['aggregates']};matched=[];human_ties=missing=0
    for pair in man['pairs']:
        a0,b0=pair['first_case'],pair['second_case']
        if a0 not in new_by or b0 not in new_by:continue
        x,y=new_by[a0],new_by[b0]
        if x['rating'] is None or y['rating'] is None or refs[a0]['mean_exact'] is None or refs[b0]['mean_exact'] is None:
            missing+=1;continue
        h=sign(Fraction(refs[a0]['mean_exact'])-Fraction(refs[b0]['mean_exact']))
        if not h:human_ties+=1;continue
        order={'candidate':sign(x['rating']-y['rating']),
               'cwr':sign(Fraction(str(prior[('cwr',a0,None)]['score']))-Fraction(str(prior[('cwr',b0,None)]['score']))),
               'direct':sign(prior[('direct',a0,None)]['rating']-prior[('direct',b0,None)]['rating'])}
        ab=prior[('pair',pair['pair'],'ab')]['preference'];ba=prior[('pair',pair['pair'],'ba')]['preference']
        c={m:credit(o,h) for m,o in order.items()}
        c['pairwise']=(credit({'A':1,'B':-1,'TIE':0}[ab],h)+credit({'A':-1,'B':1,'TIE':0}[ba],h))/2
        c.update({m+'_tie':order[m]==0 for m in order});matched.append(c)
    n=len(matched);methods=('candidate','cwr','direct','pairwise')
    means={m:float(sum((x[m] for x in matched),Fraction())/n) if n else None for m in methods}
    rng=random.Random(20261215);intervals={}
    for other in ('cwr','direct'):
        draws=[]
        for _ in range(10000):
            sample=[matched[rng.randrange(n)] for _ in range(n)] if n else []
            if sample:draws.append(float(sum((x['candidate']-x[other] for x in sample),Fraction())/n))
        draws.sort();intervals[other]=[draws[int((len(draws)-1)*.025)],draws[int((len(draws)-1)*.975)]] if draws else None
    vals=[x['rating'] for x in new['results'] if x['rating'] is not None]
    result={'policy':'counterfactual_imagery_development_analysis_v1','plan_sha256':PLAN,'prediction_sha256':a.prediction_sha256,
            'prior_prediction_sha256':OLD,'prior_reference_sha256':REF,'planned_cases':26,'matched_pairs':n,'human_ties':human_ties,
            'missing_pairs':missing,'mean_credit':means,'model_ties':{m:sum(x[m+'_tie'] for x in matched) for m in ('candidate','cwr','direct')},
            'candidate_minus':{m:means['candidate']-means[m] if n else None for m in ('cwr','direct')},
            'pair_bootstrap_95':intervals,'bootstrap_draws':10000,'bootstrap_seed':20261215,'bootstrap_unit':'matched pair',
            'quote_cases':sum(x['has_quote'] for x in new['results']),
            'candidate_score_distribution':{'available':len(vals),'distinct':len(set(vals)),'floor':sum(x==1 for x in vals),'ceiling':sum(x==7 for x in vals)},
            'limits':['Outcome-exposed prior cohort and reference means; not independent confirmation.',
                      'Only 13 completed pairs; shared readers and source selection are not modeled by the pair bootstrap.',
                      'Different complete elicitation methods and scales; hypothetical changes do not establish meaningful equivalence.']}
    data=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    sys.stdout.buffer.write(data)
if __name__=='__main__':main()
