"""Descriptive matched-story comparison of previously exposed Kyoto data."""
import csv, hashlib, json, math, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

HUMAN_HASH = 'ad8531a089403b5b0a9b2fae067bd1afcfb5a4544f94a2688a6460e37f9a53e8'
MODEL_HASH = '0c6deb17a57ed5d04f7a0c42388ada259924e85ba0112829571df16f84f06f37'
TOPICS = {
    'An advanced AI initiates its own permanent shutdown sequence': 'ai_shutdown',
    'A lone worker in a Japanese convenience store at 3:00 AM. The city is silent.': 'konbini',
    'A professional thief attempting to crack a high-security safe in a dark room. High tension.': 'thief',
}

def rows(path, expected):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('source hash mismatch')
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))

def rank(x):
    s = sorted(range(len(x)), key=lambda i:x[i]); result = [0.] * len(x); i = 0
    while i < len(s):
        j = i+1
        while j < len(s) and x[s[j]] == x[s[i]]: j += 1
        for k in range(i, j): result[s[k]] = (i+1+j)/2
        i = j
    return result

def rho(x,y):
    a,b = rank(x),rank(y)
    aa,bb = statistics.mean(a),statistics.mean(b)
    d = math.sqrt(sum((v-aa)**2 for v in a)*sum((v-bb)**2 for v in b))
    return sum((v-aa)*(w-bb) for v,w in zip(a,b))/d if d else None

def pairs(ids, reference, prediction, within):
    c=Counter()
    for i, a in enumerate(ids):
        for b in ids[i+1:]:
            if within and a.rsplit('_',1)[0] != b.rsplit('_',1)[0]: continue
            h=reference[a]-reference[b]; p=prediction[a]-prediction[b]
            c['reference_ties' if h == 0 else 'model_ties' if p == 0 else 'same' if h*p > 0 else 'opposite']+=1
    n=sum(c.values())-c['reference_ties']
    return {'pairs':sum(c.values()),'reference_ties':c['reference_ties'],'same':c['same'],
            'opposite':c['opposite'],'model_ties':c['model_ties'],
            'tie_half_credit':(c['same']+c['model_ties']/2)/n if n else None}

human=rows(sys.argv[1],HUMAN_HASH); models=rows(sys.argv[2],MODEL_HASH)
refs=defaultdict(lambda: defaultdict(list))
source_ids=[]
for row in human:
    ident=TOPICS[row['TOPIC']]+'_'+row['TONE'].strip().strip('"').lower()
    source_ids.append(ident)
    for k in ('O_Enjoyment','V_Style'):
        value=float(row[k]); assert 1<=value<=7; refs[ident][k].append(value)
assert len(human)==115 and len(refs)==12 and sorted(len(v['V_Style']) for v in refs.values())==[9]*5+[10]*7
refs={case:{k:statistics.mean(vals) for k,vals in axes.items()} for case,axes in refs.items()}
def pinned_json(path, digest):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=digest: raise ValueError('retained evidence hash mismatch')
    return json.loads(raw)
if len(sys.argv)>3:
    root=Path(sys.argv[3])
    mapping=pinned_json(root/'private-mapping.json','59eb93c7973b3024235d5552fc292f945fbe36de9028a5e715d1068fe1a44d27')
    targets=pinned_json(root/'private-target-means.json','43c2f70ee5a604bf06beddc9b7b8f2c41303070a8e02d491bae65fab3ebfd9be')
    qsf_by_case=defaultdict(set)
    for row in mapping['source_row_memberships']:
        qsf_by_case[source_ids[row['source_row_position']-1]].add(row['story_id'])
    assert set(qsf_by_case)==set(refs) and all(len(ids)==1 for ids in qsf_by_case.values())
    assert len({next(iter(ids)) for ids in qsf_by_case.values()})==12
    for case, ids in qsf_by_case.items():
        qsf=next(iter(ids))
        for axis,target in [('O_Enjoyment','enjoyment'),('V_Style','pleasing_style')]:
            mean=targets[qsf][target]['mean']
            assert math.isclose(refs[case][axis],mean['numerator']/mean['denominator'],rel_tol=0,abs_tol=1e-12)
groups=defaultdict(dict)
for row in models:
    key=(row['model_label'],row['model_id']); ident=row['story_id']
    assert ident not in groups[key] and ident in refs
    groups[key][ident]=row
assert len(groups)==20 and len(models)==240 and all(set(r)==set(refs) for r in groups.values())
ids=sorted(refs); output=[]
for (label,model), case_rows in sorted(groups.items()):
    result={'label':label,'model_id':model,'n':12,'axes':{}}
    for hkey,mkey in [('O_Enjoyment','enjoyment'),('V_Style','stylistic_quality')]:
        h={i:refs[i][hkey] for i in ids}; m={i:float(case_rows[i][mkey]) for i in ids}
        assert all(v.is_integer() and 1<=v<=7 for v in m.values())
        result['axes'][hkey]={'rho':rho([h[i] for i in ids],[m[i] for i in ids]),
            'mean':statistics.mean(m.values()),'floor_1':sum(v==1 for v in m.values()),
            'ceiling_7':sum(v==7 for v in m.values()),'unique':len(set(m.values())),
            'tied_pairs':sum(1 for j,a in enumerate(ids) for b in ids[j+1:] if m[a]==m[b]),
            'all_pairs':pairs(ids,h,m,False),'within_topic_pairs':pairs(ids,h,m,True)}
    output.append(result)
print(json.dumps({'human_rows':len(human),'stories':len(ids),'model_conditions':output},indent=2,allow_nan=False))
