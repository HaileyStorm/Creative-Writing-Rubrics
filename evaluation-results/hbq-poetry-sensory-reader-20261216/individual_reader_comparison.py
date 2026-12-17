"""Reproduce admitted imagery ratings and compare orders per reader, aggregate only."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
import runpy
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
VIS = Path.home()/'.codex/visualizations/2026/11/03/01a1a2a6-4320-7242-9fdc-0646e9ff6e1a'
PREP = VIS/'poetry-sensory-reader-20261216/prepared-v1'
PLAN = '1853f3634f7e4296622dcc8f4829b61310389c5880c290fd4f5ee88ff8350270'
PRED = '939f59370272f692ab37552877f92d1576d2d6e86cd432c7b62c2bb93d690d69'
REF = 'ff552f4492165b0245a2725c1d2c8b904761b93a68fbd44e6e7ac3ede626df45'
PROJECTOR = '80a903c46ebd3235f74ad129700a953eb461571ece65d44936ff96624c9a5b8c'
FREEZER = 'd9f86d58dba4661b462da85e3eafe9c62bbfd863475f61685654cd577c8b0a8f'
METHODS = ('cwr','direct','sensory','words','other_readers')

def raw(path, pin):
    b = path.read_bytes()
    if sha256(b).hexdigest()!=pin: raise ValueError('Changed input: '+path.name)
    return b

def load(path,pin): return json.loads(raw(path,pin))
def sign(a,b): return (a>b)-(a<b)

def main():
    global HERE
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private-root',type=Path,default=HERE)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    HERE=args.private_root.resolve(strict=True)
    sys.path.insert(0,str(HERE))
    raw(HERE/'freeze.py',FREEZER)
    original=raw(HERE/'project_references.py',PROJECTOR).decode('utf8')
    needle='return rows, diagnostics, {panel: len(panel_used[panel]) for panel in PANEL_IDS}'
    if original.count(needle)!=1: raise ValueError('Projector seam differs')
    # Preserve the existing qualified selection, join and duplicate logic; expose
    # its in-memory dispositions to this process without writing individual data.
    ns={'__name__':'reader_projection_for_aggregate','__file__':str(HERE/'project_references.py')}
    exec(compile(original.replace(needle, needle+', dispositions'),str(HERE/'project_references.py'),'exec'),ns)
    plan=load(PREP/'plan.json',PLAN)
    pred=load(HERE/'predictions-v1.private.json',PRED)
    reference=load(HERE/'reader-means-v1.private.json',REF)
    if (pred['plan_sha256']!=PLAN or pred['replayed_native_receipts']!=81
        or reference['predictions_sha256']!=PRED or len(plan['cases'])!=27):
        raise ValueError('Prediction or reference binding differs')
    prior=VIS/'poetry-imagery-reserve-20261214/project_references_combined_v1.py'
    raw(prior,ns['PROJECTOR_PIN']); parse_rows=runpy.run_path(str(prior))['rows']
    tools=VIS/'hanna-sol61-serial-20261130/poetry-rating-tools'
    acquired=tools/'acquisition-01'
    source=load(acquired/'acquired.json',ns['ACQ_PIN'])
    if len(source['records'])!=51 or {x['participant_id'] for x in source['records']}!=ns['BEHAVIORAL']:
        raise ValueError('Reader membership differs')
    ratings=tools/'ratings.py'; raw(ratings,ns['RATINGS_PIN'])
    ratings=SimpleNamespace(**runpy.run_path(str(ratings))); index=ratings.identity_index()
    projected,diagnostics,used,dispositions=ns['project'](plan,source['records'],index,ratings,parse_rows,acquired)
    if (projected!=reference['case_means'] or dict(diagnostics)!=reference['source_identity_diagnostics']
        or used!=reference['distinct_readers_with_usable_ratings']):
        raise ValueError('Reader projection differs from frozen means')
    values={}
    for key,observations in dispositions.items():
        if observations and len(set(observations))==1 and observations[0][0]=='valid':
            values[key]=observations[0][1]
    cases=plan['cases']; by_case={r['case_id']:r for r in pred['rows']}
    if len(by_case)!=27 or any(r['case_id'] not in by_case for r in cases): raise ValueError('Predictions differ')
    methods={}
    for case in cases:
        r=by_case[case['case_id']]
        if any(r[k]['score'] is None for k in ('cwr','direct','sensory')): raise ValueError('Incomplete common support')
        methods[case['item_id']]={k:Fraction(str(r[k]['score'])) for k in ('cwr','direct','sensory')}
        methods[case['item_id']]['words']=Fraction(r['words'])
    readers=sorted(ns['BEHAVIORAL']); pooled={m:Counter() for m in METHODS}
    individual=[]; tied=unavailable=peer_unavailable=0; peers=[]
    for reader in readers:
        counts={m:Counter() for m in METHODS}
        for left,right in combinations((c['item_id'] for c in cases),2):
            a,b=values.get((left,reader)),values.get((right,reader))
            if a is None or b is None: unavailable+=1; continue
            truth=sign(a,b)
            if not truth: tied+=1; continue
            others=[p for p in readers if p!=reader and (left,p) in values and (right,p) in values]
            if len(others)<2: peer_unavailable+=1; continue
            peers.append(len(others))
            dirs={m:sign(methods[left][m],methods[right][m]) for m in METHODS[:-1]}
            dirs['other_readers']=sign(sum(values[(left,p)] for p in others),sum(values[(right,p)] for p in others))
            for method,d in dirs.items():
                counts[method]['tie' if not d else 'agree' if d==truth else 'oppose']+=1
        n=sum(counts['cwr'].values())
        if n:
            individual.append({m:Fraction(2*counts[m]['agree']+counts[m]['tie'],2*n) for m in METHODS})
        for m in METHODS: pooled[m].update(counts[m])
    def summary(c):
        n=sum(c.values())
        return {'agree':c['agree'],'ties':c['tie'],'oppose':c['oppose'],'n':n,
                'credit':float(Fraction(2*c['agree']+c['tie'],2*n)) if n else None}
    rng=Random(20261217); draws={m:[] for m in ('cwr','sensory','words','other_readers')}
    for _ in range(4000 if individual else 0):
        sample=[individual[rng.randrange(len(individual))] for _ in individual]
        for m in draws: draws[m].append(sum((r['direct']-r[m] for r in sample),Fraction())/len(sample))
    intervals={}
    for m,x in draws.items():
        x.sort(); intervals[m]=[float(x[99]),float(x[3899])] if x else None
    out={'policy':'poetry_sensory_individual_readers_v1','plan_sha256':PLAN,'predictions_sha256':PRED,
         'reader_means_sha256':REF,'projector_sha256':PROJECTOR,'planned_poems':27,
         'planned_readers':51,'readers_with_strict_pairs':len(individual),
         'possible_reader_pairs':51*351,'missing_reader_pair_slots':unavailable,'reader_ties':tied,
         'strict_slots_excluded_for_missing_peers':peer_unavailable,
         'matched_peer_count_min':min(peers) if peers else None,'matched_peer_count_max':max(peers) if peers else None,
         'pooled':{m:summary(pooled[m]) for m in METHODS},
         'equal_reader_credit':{m:float(sum((x[m] for x in individual),Fraction())/len(individual)) if individual else None for m in METHODS},
         'direct_minus_other_equal_reader_bootstrap_95':intervals,
         'limitations':['Post-hoc development on the same 27 poems and 51 participants',
           'Reader bootstrap resamples readers but not poems; readers and poems are shared',
           'The peer reference averages other readers who rated both poems; it uses many more ratings than one model output',
           'Model and reader presentation may differ; imagery and textual specificity are related, not identical',
           'No source text, individual rating, or participant identifier is included']}
    data=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    target=args.output or HERE/'individual-reader-aggregate-v1.json'
    with target.open('xb') as f: f.write(data)
    print(json.dumps({'sha256':sha256(data).hexdigest(),'strict_pairs':out['pooled']['cwr']['n'],
                      'readers':len(individual),'equal_reader_credit':out['equal_reader_credit'],
                      'direct_minus_others_bootstrap_95':intervals,'missing':unavailable,'ties':tied}))

if __name__=='__main__': main()
