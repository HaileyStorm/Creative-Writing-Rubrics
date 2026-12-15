"""Post-hoc diagnosis of saved poetry imagery judgments; aggregate only."""
import argparse, hashlib, itertools, json
from collections import Counter
from fractions import Fraction
from pathlib import Path

PRED='2ac0e25e51f05994005514d7ded8e1caf28eccfa448f5a5d439813f9a1a47e47'
REF='820644d012289f40cf6179aa2771c97a81e42aa37e5aafbe57f51afa9a68e208'
IDS=['image_concrete','image_relation','diction','figurative','compression','no_cliche']
PREFIX='form.poetry.general_poetry.'

def read(path, expected):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=expected: raise ValueError('changed: '+path.name)
    return json.loads(raw)

def group(questions, ids, confidence=False):
    num=den=Fraction()
    for name in ids:
        q=questions[PREFIX+name]; state=q['verdict']
        if state in ('NOT_APPLICABLE','CANNOT_ASSESS'): continue
        if state not in ('YES','NO'): raise ValueError('unknown state')
        weight=Fraction(str(q['weight'])); value=Fraction(state=='YES')
        if confidence:
            c=Fraction(str(q['confidence']))
            if not 0<=c<=1: raise ValueError('invalid confidence')
            value=c if state=='YES' else 1-c
        num+=weight*value; den+=weight
    return num/den if den else None

def stats(rows, key):
    counts=Counter()
    for a,b in itertools.combinations(rows,2):
        h=a['human']-b['human']
        if not h: counts['reader_ties']+=1; continue
        d=a[key]-b[key]
        counts['ties' if not d else 'agree' if (d>0)==(h>0) else 'opposite']+=1
    n=sum(counts[k] for k in ('agree','opposite','ties'))
    return {'cases':len(rows),'strict_pairs':n,'reader_ties':counts['reader_ties'],
            'agree':counts['agree'],'opposite':counts['opposite'],'ties':counts['ties'],
            'credit':float(Fraction(2*counts['agree']+counts['ties'],2*n)) if n else None}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--study-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    p=read(a.study_root/'predictions-v2.private.json',PRED);ref=read(a.study_root/'reference-v1.private.json',REF)
    refs={r['ordinal']:r for r in ref['rows']}
    if len(p['rows'])!=25 or set(refs)!=set(range(1,26)) or ref['prediction_sha256']!=PRED: raise ValueError('study mismatch')
    counts={i:Counter() for i in IDS};rows=[]
    for x in p['rows']:
        n=x['ordinal'];score=read(a.study_root/f'live-chaudhuri-poetry-v2/case-{n:03d}/cwr/score.json',x['cwr']['score_sha256'])
        if len(score['domains'])!=1: raise ValueError('unexpected domains')
        q={v['question_id']:v for v in score['domains'][0]['questions']}
        if set(q)!={PREFIX+i for i in IDS}: raise ValueError('unexpected criteria')
        for name in IDS: counts[name][q[PREFIX+name]['verdict']]+=1
        canonical=group(q,IDS)
        if canonical is None or abs(float(canonical*100)-x['cwr']['canonical'])>0.000051: raise ValueError('score mismatch')
        confidence=group(q,IDS,True)
        if abs(confidence-Fraction(x['cwr']['confidence_projection']))>Fraction(1,100000000): raise ValueError('confidence mismatch')
        rows.append({'human':Fraction(refs[n]['vividness_mean']), 'canonical':canonical,
                     'confidence':confidence,'image_only':group(q,IDS[:2]),'direct':Fraction(x['direct'])})
    full={k:stats(rows,k) for k in ('canonical','confidence','direct')}
    matched=[r for r in rows if r['image_only'] is not None]
    subset={k:stats(matched,k) for k in ('canonical','confidence','image_only','direct')}
    original=read(a.study_root/'analysis-v1.json','537627421e6aa26486fed04521e1154b35037612bcabd89f807bf2ea0a4ef6ed')
    for k in ('canonical','direct'):
        for field in ('agree','opposite','ties','strict_pairs'):
            if full[k][field]!=original['methods_common_pairs'][k][field]: raise ValueError('prior partition mismatch')
    result={'policy':'chaudhuri_criterion_diagnostic_v1','prediction_sha256':PRED,'reference_sha256':REF,
            'criterion_states':{k:dict(v) for k,v in counts.items()},'all_cases':full,'image_only_common_subset':subset,
            'limits':['Post-hoc analysis on exposed reader data; not a preregistered or independent confirmation.',
                      'The two-leaf projection reuses saved judgments and weights; it is not a standalone judgment or full rubric.',
                      'Confidence is self-reported and uncalibrated; score or numerical resolution alone does not establish quality.',
                      'Repeated readers and dependent pairs, exposure and uncertain historical presentation limit inference.']}
    raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with a.output.open('xb') as out:out.write(raw)
    print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'result':result},sort_keys=True))

if __name__=='__main__':main()
