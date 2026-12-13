"""Compare source-label pairing with linkage-free Sigma rating estimands.

All results use the previously opened development panel; no ratings are emitted.
"""
import argparse
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import json
import math
import sys
import recount as prior

FREEZE = '0068e0159fad863c0ff0defb1c27b861f86f2a6a5b9edb681dbd9e08f53ac8d1'
ANALYSIS = 'a9e896ceddddab3ba9f372e75febfdce7b6adff1839a2ad39be1f3fdf208527f'


def load_pinned(path, digest):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError(f'Unexpected bytes: {path.name}')
    return json.loads(raw)


def credit(human, model):
    if human==0 or model==0:
        return .5
    return float(human==model)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('study_directory',type=Path)
    args=parser.parse_args()
    HERE=args.study_directory.resolve()
    plan=load_pinned(HERE/'frozen-development-v1/plan.json',prior.PLAN_SHA)
    freeze=load_pinned(HERE/'predictions-freeze-v1.json',FREEZE)
    earlier=load_pinned(HERE/'alignment-aggregate-v1.json',ANALYSIS)
    rows=prior.validate(plan,freeze)
    if any(r['disposition']!='completed' for r in rows):
        raise ValueError('Expected the complete selected panel')
    wanted={r['response_id']:r for r in rows}
    raw=(HERE/'source-test.jsonl').read_bytes()
    if sha256(raw).hexdigest()!=prior.SOURCE_SHA:
        raise ValueError('Reference source differs')
    refs={}
    for line in raw.splitlines():
        item=json.loads(line); identity=item['response_id']
        if identity not in wanted:
            continue
        spec=wanted[identity]; text=item['response_text'].encode('utf8')
        if (identity in refs or item['prompt_id']!=spec['prompt_id'] or item['writer']!=spec['writer']
                or {'bytes':len(text),'sha256':sha256(text).hexdigest()}!=spec['artifact']):
            raise ValueError('Reference passage binding differs')
        reviews={}
        for row in item['human_reviews']:
            label=row.get('reviewer')
            if not isinstance(label,str) or not label or label in reviews:
                raise ValueError('Invalid reviewer label within passage')
            reviews[label]={d:prior.value(row.get(d)) for d in prior.MAP}
        if len(reviews)!=5 or any(x is None for r in reviews.values() for x in r.values()):
            raise ValueError('Expected five complete reviews per selected passage')
        refs[identity]=reviews
    if set(refs)!=set(wanted):
        raise ValueError('Selected references missing')
    results={}
    for dimension,(direct_key,question) in prior.MAP.items():
        groups=[]
        for group in sorted({r['prompt_id'] for r in rows}):
            members=[r for r in rows if r['prompt_id']==group]
            if len(members)!=5:
                raise ValueError('Expected five passages per prompt')
            results_by_method={method:{'cwr':0.,'direct':0.,'slots':0} for method in ('matching_labels','all_cross_reviews','mean_rating')}
            for a,b in combinations(members,2):
                ar=refs[a['response_id']];br=refs[b['response_id']]
                if a['cwr'][question] not in ('YES','NO') or b['cwr'][question] not in ('YES','NO'):
                    raise ValueError('Expected comparable binary CWR states')
                model={'cwr':prior.direction(int(a['cwr'][question]=='YES'),int(b['cwr'][question]=='YES')),
                       'direct':prior.direction(a['direct'][direct_key],b['direct'][direct_key])}
                ha={k:v[dimension] for k,v in ar.items()};hb={k:v[dimension] for k,v in br.items()}
                paired=[prior.direction(ha[k],hb[k]) for k in sorted(ha.keys() & hb.keys())]
                cross=[prior.direction(x,y) for x,y in product(ha.values(),hb.values())]
                # All ratings are half points. Compare integer sums to avoid float ties.
                means=[prior.direction(sum(round(x*2) for x in ha.values()),sum(round(y*2) for y in hb.values()))]
                for method,humans in (('matching_labels',paired),('all_cross_reviews',cross),('mean_rating',means)):
                    result=results_by_method[method]
                    result['slots']+=len(humans)
                    for h in humans:
                        for name,order in model.items(): result[name]+=credit(h,order)
            old=earlier['results']['matched_dimensions'][dimension]['groups'][group]
            paired=results_by_method['matching_labels']
            if paired['slots']!=old['matched_slots']:
                raise ValueError('Original pairing denominator differs')
            for name in ('cwr','direct'):
                if not math.isclose(paired[name]/paired['slots'],old['methods'][name]['mean_credit'],abs_tol=1e-12):
                    raise ValueError('Original pairing result differs')
            groups.append(results_by_method)
        results[dimension]={}
        for method in ('matching_labels','all_cross_reviews','mean_rating'):
            results[dimension][method]={'groups':len(groups),'slots':sum(g[method]['slots'] for g in groups),
                'equal_prompt_mean_credit':{name:sum(g[method][name]/g[method]['slots'] for g in groups)/len(groups) for name in ('cwr','direct')}}
    output={'policy':'sigma_reviewer_linkage_sensitivity_v1','freeze_sha256':FREEZE,'source_sha256':prior.SOURCE_SHA,
            'prior_aggregate_sha256':ANALYSIS,'dimensions':results,
            'method':'Within each prompt and passage pair compare matching reviewer labels, all 25 cross-passage review pairs, or the two passage mean ratings. Score direction agreement as one, disagreement zero, any tie one half; average prompt groups equally.',
            'limitations':'Different estimands, not alternative confidence intervals. Matching labels assumes cross-passage identity; source documentation inspected does not establish that identity. All-cross reviews include both label-matched and unmatched pairs and do not require that assumption. Means use the same five ratings, not independent consensus or ground truth. Ratings and comparisons are dependent; source human provenance and passage presentation remain unverified. Dataset exposure and construct mismatch make this developmental, not confirmation or model ranking.'}
    payload=(json.dumps(output,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    sys.stdout.buffer.write(payload)


if __name__=='__main__':
    main()
