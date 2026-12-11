"""Descriptive reference coverage and floor/ceiling for frozen feedback pairs."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json,math,zipfile

ROOT=Path(__file__).resolve().parent
ARCHIVE_SHA='2f4bba59a6bd85a26607f33a855a7d1aaedff1db6901e09b73712c4e9e2fbcfd'
PLAN_SHA='a65662ad356cb2aff3e15445eb5d8e814cc2ab2afafc4c7cb7ea6ba4cae0b58f'
DIMENSIONS=('specificity','correctness','error-detection','relevance','perfect-agree')
def h(b):return sha256(b).hexdigest()
def main():
    raw=(ROOT/'matched-feedback-plan-v1.json').read_bytes()
    if h(raw)!=PLAN_SHA:raise ValueError('plan mismatch')
    plan=json.loads(raw)
    archive=ROOT/'data.zip'
    if h(archive.read_bytes())!=ARCHIVE_SHA:raise ValueError('archive mismatch')
    expected={x['example_id']:x for p in plan['pairs'] for x in p['records']}
    if len(expected)!=42:raise ValueError('unexpected sample')
    selected={}
    with zipfile.ZipFile(archive) as z,z.open('data/human_ratings.jsonl') as f:
        for line in f:
            row=json.loads(line)
            key=row['example_id']
            if key not in expected:continue
            if key in selected:raise ValueError('duplicate')
            ref=expected[key]
            if any(row[k]!=v for k,v in ref['metadata'].items()):raise ValueError('metadata mismatch')
            if any(h(row[k].encode('utf-8'))!=v for k,v in ref['field_sha256'].items()):raise ValueError('content mismatch')
            values={}
            for dim in DIMENSIONS:
                value=row[dim]
                if isinstance(value,bool) or not isinstance(value,(float,int)):raise ValueError('rating type')
                if math.isnan(value):values[dim]=None
                elif not math.isfinite(value) or not 0<=value<=1:raise ValueError('rating range')
                else:values[dim]=float(value)
            selected[key]=values
    if set(selected)!=set(expected):raise ValueError('missing')
    result={}
    for dim in DIMENSIONS:
        counts=Counter()
        for values in selected.values():
            val=values[dim]
            counts['missing' if val is None else 'minimum' if val==0 else 'maximum' if val==1 else 'interior']+=1
        pairs=Counter()
        for pair in plan['pairs']:
            a,b=(selected[x['example_id']][dim] for x in pair['records'])
            pairs['missing' if a is None or b is None else 'tie' if a==b else 'different']+=1
        result[dim]={'records':{k:counts[k] for k in ('minimum','interior','maximum','missing')},
                     'pairs':{k:pairs[k] for k in ('different','tie','missing')}}
    output={'policy':'storyfeedback_reference_distributions_v1','archive_sha256':ARCHIVE_SHA,'plan_sha256':PLAN_SHA,
      'records':42,'pairs':21,'dimensions':result,
      'limits':['Aggregates of existing human feedback ratings, not new judgments; record counts are not independent annotators.',
       'Missingness and ties reflect the source annotation branching and available aggregate values; missing is not zero.',
       'Perfect-agree applies only to relevant feedback, and relevance uses the uncorrupted original; do not compare unqualified conditions.',
       'These development data and public examples were previously exposed; no CWR scores, inference, causal claim or promotion is established.']}
    encoded=(json.dumps(output,indent=2,sort_keys=True)+'\n').encode()
    with (ROOT/'reference-distributions-v1.json').open('xb') as f:f.write(encoded)
    print(json.dumps({'sha256':h(encoded),**output},sort_keys=True))
if __name__=='__main__':main()
