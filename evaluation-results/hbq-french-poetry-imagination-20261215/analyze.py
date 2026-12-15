"""Analyze the frozen 19-poem suffix against the selected reader means."""
import argparse,hashlib,json,random
from fractions import Fraction
from pathlib import Path
from statistics import mean
R=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def load(path,expected):
    b=path.read_bytes()
    if sha(b)!=expected:raise ValueError('Input hash differs')
    return json.loads(b)
def fraction(x):return None if x is None else Fraction(str(x))
def pair_stats(rows,key):
    n=ties=correct=opposite=human_ties=0
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            if a['human']==b['human']:human_ties+=1;continue
            x,y=a[key],b[key]
            if x is None or y is None:continue
            n+=1
            d=(x>y)-(x<y);h=(a['human']>b['human'])-(a['human']<b['human'])
            if d==0:ties+=1
            elif d==h:correct+=1
            else:opposite+=1
    return {'strict_pairs':n,'human_ties':human_ties,'correct':correct,'ties':ties,
            'opposite':opposite,'pair_accuracy':(correct+0.5*ties)/n if n else None}
def ranks(values):
    order=sorted(range(len(values)),key=values.__getitem__); out=[0.0]*len(values);i=0
    while i<len(order):
        j=i+1
        while j<len(order) and values[order[j]]==values[order[i]]:j+=1
        for k in range(i,j):out[order[k]]=(i+j-1)/2
        i=j
    return out
def spearman(xs,ys):
    if len(xs)<2:return None
    a,b=ranks(xs),ranks(ys);ma,mb=mean(a),mean(b)
    va=sum((x-ma)**2 for x in a);vb=sum((y-mb)**2 for y in b)
    return sum((x-ma)*(y-mb) for x,y in zip(a,b))/(va*vb)**.5 if va and vb else None
def main():
    p=argparse.ArgumentParser();p.add_argument('--prediction-sha256',required=True);p.add_argument('--reference-sha256',required=True);args=p.parse_args()
    pred=load(R/'predictions-suffix-v1.private.json',args.prediction_sha256)
    ref=load(R/'references-suffix-v1.private.json',args.reference_sha256)
    if ref['prediction_sha256']!=args.prediction_sha256 or len(pred['rows'])!=19 or len(ref['rows'])!=19:
        raise ValueError('Input binding differs')
    rows=[]
    for a,b in zip(pred['rows'],ref['rows']):
        if a['ordinal']!=b['ordinal'] or a['source_ordinal']!=b['source_ordinal']:raise ValueError('Case mapping differs')
        if b['mean'] is None:continue
        rows.append({'human':fraction(b['mean']),'canonical':fraction(a['cwr']['canonical']),
                     'projection':fraction(a['cwr']['confidence_projection']),
                     'direct':fraction(a['direct']),'words':Fraction(a['words'])})
    result={'cases_planned':20,'first_case_held':1,'cases_in_suffix':19,'matched_reader_means':len(rows),
            'reader_judgment_counts':sorted({x['trusted_judgments'] for x in ref['rows'] if x['trusted_judgments'] is not None}),
            'methods':{},'prediction_sha256':args.prediction_sha256,'reference_sha256':args.reference_sha256,
            'limitations':['Q4 field mapping follows published question order but exact survey mapping is unverified',
                           'generated short French poems, crowd readers and possible shared raters',
                           'human imagination is broader than sensory imagery; pairs are dependent']}
    for key in ('canonical','projection','direct','words'):
        matched=[x for x in rows if x[key] is not None];stats=pair_stats(matched,key)
        stats['available_cases']=len(matched)
        stats['spearman']=spearman([x[key] for x in matched],[x['human'] for x in matched])
        if key in ('canonical','projection','direct'):
            low,high={'canonical':(0,100),'projection':(0,1),'direct':(1,5)}[key]
            stats['floor_cases']=sum(x[key]==low for x in matched)
            stats['ceiling_cases']=sum(x[key]==high for x in matched)
        result['methods'][key]=stats
    matched=[x for x in rows if x['direct'] is not None and x['canonical'] is not None]
    result['direct_minus_canonical']=None
    a,b=pair_stats(matched,'direct'),pair_stats(matched,'canonical')
    if a['strict_pairs'] and b['strict_pairs']:
        result['direct_minus_canonical']=a['pair_accuracy']-b['pair_accuracy']
    rng=random.Random(20261215);diff=[]
    for _ in range(2000):
        sample=[matched[rng.randrange(len(matched))] for _ in matched] if matched else []
        x,y=pair_stats(sample,'direct'),pair_stats(sample,'canonical')
        if x['strict_pairs'] and y['strict_pairs']:diff.append(x['pair_accuracy']-y['pair_accuracy'])
    diff.sort()
    result['direct_minus_canonical_bootstrap_95']=[diff[int(.025*(len(diff)-1))],diff[int(.975*(len(diff)-1))]] if diff else None
    result['exploratory_screen_available']=len(matched)>=15 and a['strict_pairs']>=60
    result['exploratory_screen_met']=result['exploratory_screen_available'] and result['direct_minus_canonical']>=.05
    data=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with (R/'analysis-suffix.json').open('xb') as f:f.write(data)
    print(json.dumps({'analysis_sha256':sha(data),'matched':len(rows),'strict_pairs':a['strict_pairs']}))
if __name__=='__main__':main()
