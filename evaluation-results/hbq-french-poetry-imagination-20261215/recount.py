"""Independent matched-pair and scale recount of frozen poetry outcomes."""
import argparse,hashlib,json,statistics
from fractions import Fraction
from itertools import combinations
from pathlib import Path
PRED='80ab55958e3e16f1fa9e327933ad9b332268acbfdf221669903e4b564d9e75ca'
REF='6bd7746c170ca7bf28c2250b8db8bc65814de6abc60c1203f6795fd5db7a1472'
def load(path,expected):
    b=path.read_bytes()
    if hashlib.sha256(b).hexdigest()!=expected:raise ValueError('Input mismatch')
    return json.loads(b)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--study-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    a=load(args.study_root/'predictions-suffix-v1.private.json',PRED);b=load(args.study_root/'references-suffix-v1.private.json',REF)
    if b['prediction_sha256']!=PRED or len(a['rows'])!=19 or len(b['rows'])!=19:raise ValueError('Missing cases')
    rows=[]
    for p,r in zip(a['rows'],b['rows'],strict=True):
        if p['ordinal']!=r['ordinal'] or p['source_ordinal']!=r['source_ordinal'] or r['mean'] is None:raise ValueError('Bad mapping')
        rows.append({'reference':Fraction(r['mean']),'canonical':Fraction(str(p['cwr']['canonical'])),
                     'projection':Fraction(p['cwr']['confidence_projection']),
                     'direct':Fraction(p['direct']),'words':Fraction(p['words'])})
    states={m:{'correct':0,'tie':0,'opposite':0} for m in ('canonical','projection','direct','words')}
    human_ties=0
    for x,y in combinations(rows,2):
        h=x['reference']-y['reference']
        if not h:human_ties+=1;continue
        for m in states:
            d=x[m]-y[m]
            key='tie' if not d else 'correct' if (d>0)==(h>0) else 'opposite'
            states[m][key]+=1
    if human_ties!=9 or states!={'canonical':{'correct':63,'tie':30,'opposite':69},
                                 'projection':{'correct':76,'tie':0,'opposite':86},
                                 'direct':{'correct':85,'tie':49,'opposite':28},
                                 'words':{'correct':95,'tie':6,'opposite':61}}:
        raise ValueError('Pair partition differs')
    distributions={}
    for m,lo,hi in [('canonical',0,100),('projection',0,1),('direct',1,5),('reference',1,5)]:
        vals=[x[m] for x in rows];width=Fraction(hi-lo,10)
        distributions[m]={'distinct':len(set(vals)),'exact_floor':sum(x==lo for x in vals),
            'exact_ceiling':sum(x==hi for x in vals),'near_floor':sum(x<=lo+width for x in vals),
            'near_ceiling':sum(x>=hi-width for x in vals)}
    ranks={m:statistics.correlation([float(x[m]) for x in rows],[float(x['reference']) for x in rows],method='ranked')
           for m in states}
    out={'policy':'french_poetry_independent_recount_v1','matched':19,'strict_pairs':162,'human_ties':human_ties,
         'pair_partitions':states,'score_distributions':distributions,'spearman':ranks,
         'prediction_sha256':PRED,'reference_sha256':REF}
    data=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with args.output.open('xb') as f:f.write(data)
    print(json.dumps({'sha256':hashlib.sha256(data).hexdigest(),'result':out},sort_keys=True))
if __name__=='__main__':main()
