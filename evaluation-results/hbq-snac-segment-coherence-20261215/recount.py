"""Independently recount released-mark overlaps using merged intervals."""
import hashlib, json
from pathlib import Path

r=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(name,pin):
    raw=(r/name).read_bytes()
    if sha(raw)!=pin:raise ValueError('Changed source '+name)
    return json.loads(raw)
p=load('predictions-v1.private.json','1e39031a436429ad954d10869099617b3030d48b94260bd76ff6c06d4e9e1117')
h=load('references-v1.private.json','4dc40f3d6552e780c3a6d26c884c42d83293544d3814a1209dfa0d2b555c3727')
a=load('analysis-v1.json','127cf918758cc97886c3f5ef20e657e6a711acb8bb325c745727e2550c9af952')
def merge(intervals):
    out=[]
    for x,y in sorted(intervals):
        if out and x<=out[-1][1]:out[-1]=(out[-1][0],max(out[-1][1],y))
        else:out.append((x,y))
    return out
def locate(text, strings):
    positions=[]; unusable=0
    for word in strings:
        first=text.find(word)
        if not word or first<0 or text.find(word,first+1)>=0:unusable+=1
        else:positions.append((first,first+len(word)))
    return merge(positions),unusable
def size(x):return sum(b-a for a,b in x)
def cross(x,y):return sum(max(0,min(b,d)-max(a,c)) for a,b in x for c,d in y)
def run(vote):
    sums={k:0.0 for k in ('cwr','direct','whole_segment')};eligible=0;no_mark=0;unusable=0
    classes={'marked':0,'unmarked':0};correct={k:0 for k in ('cwr','direct','all_marked')};abstain={'cwr':0,'direct':0}
    for i,(row,ref) in enumerate(zip(p['cases'],h['cases'],strict=True),1):
        if any(row[k]!=ref[k] for k in ('ordinal','segment_sha256','summary_key_sha256','segment_key_sha256')) or row['ordinal']!=i:raise ValueError('Case mismatch')
        raw=(r/f'reserved-v1/case-{i:03d}/segment.txt').read_bytes()
        if sha(raw)!=row['segment_sha256']:raise ValueError('Text mismatch')
        text=raw.decode('utf8')
        words=[e['span'] for e in ref['errors'] if e['error_type'] in {'CharE','RefE','SceneE','InconE'} and e['votes']>=vote]
        truth=bool(words);classes['marked' if truth else 'unmarked']+=1
        decisions={'cwr':row['cwr_mark'],'direct':None if row['direct_coherence'] is None else row['direct_coherence']<=3,'all_marked':True}
        for k,v in decisions.items():
            if v is None:abstain[k]+=1
            elif v==truth:correct[k]+=1
        gold,bad=locate(text,words)
        if not words:no_mark+=1;continue
        if bad:unusable+=1;continue
        if not gold:raise ValueError('Empty reference')
        eligible+=1
        for k,quotes in [('cwr',row['cwr_no_quotes']),('direct',row['direct_quotes']),('whole_segment',[text])]:
            candidate,_=locate(text,quotes)
            sums[k]+=2*cross(gold,candidate)/(size(gold)+size(candidate))
    means={k:(v/eligible if eligible else None) for k,v in sums.items()}
    return {'eligible':eligible,'no_mark':no_mark,'unusable_reference':unusable,'classes':classes,'correct':correct,'abstain':abstain,'macro_f1':means}
out={str(v):run(v) for v in (1,2)}
for v,name in [(1,'primary'),(2,'votes_at_least_2')]:
    expected=a[name];got=out[str(v)]
    if got['eligible']!=expected['exclusions_and_eligible'].get('eligible',0) or got['classes']!=expected['segment_classes']:raise ValueError('Count mismatch')
    for method,value in got['macro_f1'].items():
        if value is not None and abs(value-expected['macro'][method]['f1'])>1e-12:raise ValueError('F1 mismatch')
data=(json.dumps({'policy':'snac_interval_recount_v1','results':out},sort_keys=True,indent=2)+'\n').encode()
with (r/'recount-v1.json').open('xb') as f:f.write(data)
print(json.dumps({'sha256':sha(data),'results':out}))
