"""Aggregate-only sensitivity on already-open PsychDepth data; no model calls."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
import hashlib
import io
from itertools import combinations
import json
from pathlib import Path
import re
import runpy
import sys

VIS = Path(sys.argv[1])
P = VIS / 'psychdepth-practical-20261208'
A = VIS / 'psychdepth-author-pds-20261214'
I = VIS / 'psychdepth-input-extractor-20261203/inputs-v1'

def read(path, pin):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError('digest mismatch: ' + path.name)
    return raw

read(P / 'domain_reader_association_v1.py', '9ec6574f66aff10106b89eb0b340c55f79478d430c0ead581decfddf9c58b05c')
api = runpy.run_path(str(P / 'domain_reader_association_v1.py'))
load = api['load']
proj = load(P/'reference_projection.py', 'ad6178fb9893f33927219c4b25352dd0a72f105d1aced4aa5f364a429240ffec')
scanner = load(VIS/'psychdepth-cohort-v2-20261203/projector.py', 'e0937c90177f0325929fbb6523ff288272ba2739c6a2359460c99edacfb25318')
queue_raw = read(VIS/'psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json', '01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736')
inventory = json.loads(read(P/'verified-predictions/manifest-known-through-061.json', '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'))
inputs = json.loads(read(I/'manifest.json', 'ca78a0ed227116f18be2eddd5a7d7722b1eeebff883e5c87e6d6be10f24cf7a2'))
refs = proj.project(read(VIS/'psychdepth-inputs-20261203/human_annotations.csv', '7ff10ab2466e52ad9085d71cf30dde8db0b3335d6190eb517e2c45c044867c6c'), queue_raw, scanner)
readers = sorted({r['participant_id'] for r in refs})
lookup = {(r['study_id'],r['participant_id']): r for r in refs}
queue = {r['ordinal']: r for r in json.loads(queue_raw)['entries']}
fields = {r['ordinal']: r['fields']['text'] for r in inputs['entries']}
entries = [r for r in inventory['records'] if r['case'] >= 5]
assert len(entries)==51 and len(readers)==5
selected = {queue[e['case']]['story_id']: queue[e['case']] for e in entries}
assert len(selected)==51
authors={}
for name, filename, pin, label in (
    ('gpt4','gpt-4_annotations.csv','57a9f73f31558a6ac42c9fa471908d01e8125d3d5706c2aedb994200cf529aee','gpt-4'),
    ('gpt35','gpt-3.5_annotations.csv','864241376cd881b8c7dc84dd5fb478a6cc26c1bb285552c48b159f9d7d9b1cae','gpt-3.5')):
    grouped=defaultdict(list)
    for row in csv.DictReader(io.StringIO(read(A/filename,pin).decode('utf-8-sig'),newline='')):
        sid=row['story_id']
        if sid in selected:
            q=selected[sid]
            assert (row['model_short'],row['strategy'],row['llm_annotator']) == (q['model_short'],q['strategy'],label)
            grouped[sid].append(row)
    assert set(grouped)==set(selected)
    values={}
    for sid, records in grouped.items():
        assert len(records)==3 and {r['participant_id'] for r in records}=={'0','1','2'}
        vals=[F(r[k]) for r in records for k in ('authenticity_score','empathy_score','engagement_score','emotion_provoking_score','narrative_complexity_score')]
        assert all(1<=v<=5 for v in vals)
        values[sid]=sum(vals,F())/15
    authors[name]=values

groups=defaultdict(list)
for entry in entries:
    n=entry['case']; q=queue[n]
    raw=read(P/f'verified-predictions/case-{n:03d}.json',entry['sha256'])
    assert len(raw)==entry['bytes']
    pred=json.loads(raw); field=fields[n]
    story=read(I/field['relative_path'],field['UTF8_file']['sha256'])
    assert len(story)==field['UTF8_file']['bytes']
    words=len(re.findall(r'\w+',story.decode('utf-8').casefold()))
    assert words
    labels=[]
    for reader in readers:
        cells=[lookup[q['study_id'],reader][k] for k in proj.QUALITY]
        assert all(type(x) is int for x in cells)
        labels.append(F(sum(cells),len(cells)))
    groups[q['premise_id']].append({'words':words,'cwr':F(pred['cwr']), 'pds':F(pred['pds']),
        'gpt4':authors['gpt4'][q['story_id']],'gpt35':authors['gpt35'][q['story_id']], 'labels':labels})

methods=('cwr','pds','gpt4','gpt35','words')
def evaluate(limit):
    per_group={}; counts={m:Counter() for m in methods}; pair_count=0; story_ids=set()
    for group,rows in groups.items():
        pairs=[(a,b) for a,b in combinations(rows,2) if F(abs(a['words']-b['words']),max(a['words'],b['words']))<=limit]
        if not pairs: continue
        pair_count+=len(pairs)
        for a,b in pairs: story_ids.update((id(a),id(b)))
        sums={m:F() for m in methods}
        for a,b in pairs:
            for i in range(5):
                human=(a['labels'][i]>b['labels'][i])-(a['labels'][i]<b['labels'][i])
                for m in methods:
                    d=(a[m]>b[m])-(a[m]<b[m])
                    counts[m]['human_ties']+=human==0
                    counts[m]['model_ties']+=d==0
                    result='tie' if not d or not human else ('agree' if d==human else 'oppose')
                    counts[m][result]+=1
                    sums[m]+=F(1,2) if result=='tie' else int(result=='agree')
        per_group[group]={m:sums[m]/(5*len(pairs)) for m in methods}
    assert pair_count==({F(1,10):33,F(1,5):51}[limit])
    mean={m:sum((g[m] for g in per_group.values()),F())/len(per_group) for m in methods}
    diffs={}
    for m in methods[1:]:
        ds=[g[m]-g['cwr'] for g in per_group.values()]
        loo=[(sum(ds,F())-d)/(len(ds)-1) for d in ds]
        diffs[m]={'mean':float(mean[m]-mean['cwr']),'leave_one_premise_out_range':[float(min(loo)),float(max(loo))]}
    return {'pairs':pair_count,'stories':len(story_ids),'premises':len(per_group),'reader_pair_slots':pair_count*5,
        'equal_premise_credit':{m:float(mean[m]) for m in methods},'partitions':{m:dict(counts[m]) for m in methods},'minus_cwr':diffs}

result={'policy':'psychdepth_length_matched_posthoc_v1','10_percent':evaluate(F(1,10)),'20_percent':evaluate(F(1,5)),
 'limitations':['Previously exposed, selected stories and five recurring readers; pairs are dependent.',
 'Length restriction is not causal adjustment or independent confirmation.',
 'Author GPT outputs are historical and do not attest exact displayed text or provider; current adapted PDS and CWR used different prompts.']}
print(json.dumps(result,indent=2,sort_keys=True,allow_nan=False))
