"""Contrast the same six saved verdicts across two different poetry cohorts."""
import argparse,hashlib,json
from collections import Counter
from pathlib import Path
EN='4166e29ade216899e7576541422f12d4de1826c1916a1af588989c57da09c4f5'
FR='80ab55958e3e16f1fa9e327933ad9b332268acbfdf221669903e4b564d9e75ca'
IDS=['image_concrete','image_relation','diction','figurative','compression','no_cliche']
def load(p,pin):
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Changed input: '+p.name)
    return json.loads(raw)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--visual-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    e=a.visual_root/'poetry-imagery-reserve-20261214';f=a.visual_root/'french-poetry-20261215'
    english=load(e/'predictions-combined-v1.private.json',EN);french=load(f/'predictions-suffix-v1.private.json',FR)
    erows=[x for x in english['results'] if x['kind']=='cwr'];frows=french['rows']
    if len(erows)!=26 or len(frows)!=19:raise ValueError('Unexpected completed cohort size')
    groups={'english':{k:Counter() for k in IDS},'french':{k:Counter() for k in IDS}}
    def add(group,score):
        if len(score['domains'])!=1:raise ValueError('Unexpected domain')
        questions=score['domains'][0]['questions']
        if {x['question_id'].rsplit('.',1)[-1] for x in questions}!=set(IDS):raise ValueError('Criterion mismatch')
        for x in questions:groups[group][x['question_id'].rsplit('.',1)[-1]][x['verdict']]+=1
    for row in erows:
        files=[d/row['case']/'cwr/score.json' for d in [e/'live-imagery-v1',e/'live-imagery-suffix-v1']]
        found=[p for p in files if p.is_file()]
        if len(found)!=1:raise ValueError('Ambiguous English score')
        add('english',load(found[0],row['score_sha256']))
    for n,row in enumerate(frows,1):
        add('french',load(f/f'live-french-poetry-suffix-v1/case-{n:03d}/cwr/score.json',row['cwr']['score_sha256']))
    output={'policy':'poetry_criterion_cross_cohort_v1','english_cases':26,'french_cases':19,
            'english_prediction_sha256':EN,'french_prediction_sha256':FR,
            'states':{g:{k:dict(v) for k,v in q.items()} for g,q in groups.items()},
            'limitations':['Different cohorts, poem forms, generator sources, source contexts, reference constructs and prior exposure; not a controlled language test.',
                           'English counts cover all 26 completed poems, not only the 24 poems in strict human-reference pairs.',
                           'The same six question definitions were judged in separate model calls; constant states do not prove correctness or cause.']}
    raw=(json.dumps(output,sort_keys=True,indent=2)+'\n').encode()
    with a.output.open('xb') as f:f.write(raw)
    print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'result':output},sort_keys=True))
if __name__=='__main__':main()
