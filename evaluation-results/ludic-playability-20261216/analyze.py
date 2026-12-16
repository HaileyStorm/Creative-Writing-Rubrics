"""Analyze the frozen matched playability predictions and expert means."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parent
PLAN_SHA='19b69ea739cd4f8efb59d64db30014802cfa567467273e68e23da612306afef3'
METHODS=('canonical','confidence','direct','lpi','word_count')

def sha(raw):return hashlib.sha256(raw).hexdigest()
def checked(path,expected):
    raw=path.read_bytes()
    if sha(raw)!=expected:raise ValueError('Input differs: '+path.name)
    return json.loads(raw)
def number(value):
    if value is None:return None
    if type(value) not in (int,float,str):raise ValueError('Unsupported score type')
    result=Fraction(str(value))
    return result
def pair_counts(rows,method):
    counts=Counter()
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            h=(a['reference']>b['reference'])-(a['reference']<b['reference'])
            if h==0:counts['reference_ties']+=1;continue
            p=(a[method]>b[method])-(a[method]<b[method])
            counts['correct' if p==h else 'tie' if p==0 else 'wrong']+=1
    n=counts['correct']+counts['tie']+counts['wrong']
    return {'correct':counts['correct'],'tie':counts['tie'],'wrong':counts['wrong'],
            'reference_ties':counts['reference_ties'],'strict_pairs':n,
            'credit':Fraction(2*counts['correct']+counts['tie'],2*n) if n else None}
def endpoints(rows,key,low,high):
    values=[row[key] for row in rows];lo=Fraction(low);hi=Fraction(high);margin=(hi-lo)/10
    return {'floor_exact':sum(v==lo for v in values),'ceiling_exact':sum(v==hi for v in values),
            'floor_within_10_percent':sum(v<=lo+margin for v in values),
            'ceiling_within_10_percent':sum(v>=hi-margin for v in values)}
def percentile(values,p):
    values=sorted(values);position=(len(values)-1)*p;low=math.floor(position);high=math.ceil(position)
    return values[low]+(values[high]-values[low])*(position-low)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--reference-sha256',required=True)
    args=parser.parse_args()
    freeze=checked(ROOT/'predictions-freeze-v1.json',args.freeze_sha256)
    refs=checked(ROOT/'reference-projection-v1.json',args.reference_sha256)
    if freeze.get('plan_sha256')!=PLAN_SHA or refs.get('freeze_sha256')!=args.freeze_sha256:
        raise ValueError('Study binding differs')
    prediction=freeze['cases'];reference=refs['cases']
    refs_by_id={row['item_id']:row for row in reference}
    if len(prediction)!=36 or len(refs_by_id)!=36 or len(reference)!=36 or {x['item_id'] for x in prediction}!=set(refs_by_id):
        raise ValueError('Case membership differs')
    missing=Counter();rows=[];statuses=Counter()
    for item in prediction:
        ref=refs_by_id[item['item_id']];statuses[item['score_status']]+=1
        if ref['reference_state']!='eligible':missing[ref['reference_state']]+=1;continue
        data={'reference':number(ref['overall_mean_fraction']),
              'canonical':number(item['canonical']),'confidence':number(item['confidence_fraction']),
              'direct':number(item['direct']),'lpi':number(ref['author_lpi']),'word_count':number(item['word_count'])}
        absent=[key for key in METHODS if data[key] is None]
        if absent:
            for key in absent:missing['missing_'+key]+=1
            continue
        if not (1<=data['reference']<=7 and 0<=data['canonical']<=100 and 0<=data['confidence']<=1
                and 1<=data['direct']<=7 and 0<=data['lpi']<=1 and data['word_count']>0):
            raise ValueError('Score outside its stated range')
        rows.append(data)
    results={key:pair_counts(rows,key) for key in METHODS}
    rng=random.Random(20261216);draws={key:[] for key in ('canonical','direct','lpi')};omitted=0
    if rows:
        for _ in range(5000):
            sample=[rows[rng.randrange(len(rows))] for _ in rows]
            scores={key:pair_counts(sample,key)['credit'] for key in ('confidence','canonical','direct','lpi')}
            if any(value is None for value in scores.values()):omitted+=1;continue
            for key in draws:draws[key].append(float(scores['confidence']-scores[key]))
    else:omitted=5000
    intervals={key:([percentile(v,.025),percentile(v,.975)] if v else None) for key,v in draws.items()}
    strict=results['confidence']['strict_pairs']
    required=len(rows)>=24 and strict>=100 and all(results[key]['credit'] is not None for key in METHODS)
    passes=(required and results['confidence']['credit']-results['canonical']['credit']>=Fraction(5,100)
            and results['confidence']['credit']-results['direct']['credit']>=Fraction(-3,100)
            and results['confidence']['credit']-results['lpi']['credit']>=Fraction(-3,100))
    for result in results.values():
        if result['credit'] is not None:result['credit']=float(result['credit'])
    result={'policy':'ludic_playability_analysis_v1','plan_sha256':PLAN_SHA,'freeze_sha256':args.freeze_sha256,
            'reference_sha256':args.reference_sha256,'planned_cases':36,'matched_cases':len(rows),
            'missing_reasons_nonexclusive':dict(sorted(missing.items())),'score_status_all_cases':dict(sorted(statuses.items())),
            'methods':results,'endpoints':{key:endpoints(rows,key,*bounds) for key,bounds in
                {'canonical':(0,100),'confidence':(0,1),'direct':(1,7),'lpi':(0,1),'reference':(1,7)}.items()},
            'screen':'pass' if passes else 'fail' if required else 'unavailable',
            'bootstrap':{'seed':20261216,'draws':5000,'omitted_no_strict_pairs':omitted,'confidence_minus_intervals':intervals},
            'limitations':'Task-specific and post-processing comparison; story and rater dependence, source selection, one game setting, model context and prior exposure remain. LPI is supplied, not independently replayed. Confidence is uncalibrated.'}
    encoded=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with (ROOT/'aggregate-v1.json').open('xb') as handle:
        handle.write(encoded);handle.flush();os.fsync(handle.fileno())
    print(json.dumps({'matched':len(rows),'strict_pairs':strict,'screen':result['screen'],'sha256':sha(encoded)}))

if __name__=='__main__':main()
