"""Post-hoc criterion diagnosis using the already frozen French poetry study."""
import argparse,hashlib,json,statistics
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
PRED='80ab55958e3e16f1fa9e327933ad9b332268acbfdf221669903e4b564d9e75ca'
REF='6bd7746c170ca7bf28c2250b8db8bc65814de6abc60c1203f6795fd5db7a1472'
PREFIX='form.poetry.general_poetry.'
IDS=['image_concrete','image_relation','diction','figurative','compression','no_cliche']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path,expected):
    b=path.read_bytes()
    if sha(b)!=expected:raise ValueError('Changed input: '+path.name)
    return json.loads(b)
def group(q,ids,confidence=False):
    numerator=denominator=Fraction()
    for i in ids:
        x=q[PREFIX+i]
        if x['verdict'] in ('NOT_APPLICABLE','CANNOT_ASSESS'):continue
        if x['verdict'] not in ('YES','NO'):raise ValueError('Unexpected verdict')
        weight=Fraction(str(x['weight']));value=Fraction(int(x['verdict']=='YES'))
        if confidence:
            c=Fraction(str(x['confidence']))
            if not 0<=c<=1:raise ValueError('Confidence outside range')
            value=c if x['verdict']=='YES' else 1-c
        numerator+=weight*value;denominator+=weight
    return numerator/denominator if denominator else None
def stats(rows,key):
    available=[x for x in rows if x[key] is not None]
    counts=Counter()
    for a,b in combinations(available,2):
        human=a['human']-b['human']
        if not human:counts['human_tie']+=1;continue
        delta=a[key]-b[key]
        counts['tie' if not delta else 'correct' if (delta>0)==(human>0) else 'opposite']+=1
    n=counts['tie']+counts['correct']+counts['opposite']
    return {'cases':len(available),'strict_pairs':n,'human_ties':counts['human_tie'],
            'correct':counts['correct'],'ties':counts['tie'],'opposite':counts['opposite'],
            'credit':(counts['correct']+.5*counts['tie'])/n if n else None,
            'spearman':statistics.correlation([float(x[key]) for x in available],[float(x['human']) for x in available],method='ranked') if len(set(x[key] for x in available))>1 else None}
def main():
    p=argparse.ArgumentParser();p.add_argument('--study-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    pred=read(a.study_root/'predictions-suffix-v1.private.json',PRED);ref=read(a.study_root/'references-suffix-v1.private.json',REF)
    if ref['prediction_sha256']!=PRED or len(pred['rows'])!=19 or len(ref['rows'])!=19:raise ValueError('Study mismatch')
    rows=[];counts={i:Counter() for i in IDS}
    note_counts={i:Counter() for i in ('diction','no_cliche')}
    for n,(x,y) in enumerate(zip(pred['rows'],ref['rows'],strict=True),1):
        if x['ordinal']!=n or y['ordinal']!=n or x['source_ordinal']!=y['source_ordinal'] or y['mean'] is None:raise ValueError('Case mismatch')
        score=read(a.study_root/f'live-french-poetry-suffix-v1/case-{n:03d}/cwr/score.json',x['cwr']['score_sha256'])
        if len(score['domains'])!=1:raise ValueError('Unexpected domains')
        q={z['question_id']:z for z in score['domains'][0]['questions']}
        if set(q)!={PREFIX+i for i in IDS}:raise ValueError('Unexpected criteria')
        for i in IDS:counts[i][q[PREFIX+i]['verdict']]+=1
        verdict_raw=(a.study_root/f'live-french-poetry-suffix-v1/case-{n:03d}/cwr/verdicts.jsonl').read_bytes()
        if sha(verdict_raw)!=x['cwr']['verdicts_sha256']:raise ValueError('Verdicts changed')
        verdicts={z['question_id']:z for z in (json.loads(line) for line in verdict_raw.splitlines())}
        poem_raw=(a.study_root/f'prepared-v2/case-{n:03d}/story.txt').read_bytes()
        if sha(poem_raw)!=x['story_sha256']:raise ValueError('Poem changed')
        poem=poem_raw.decode('utf8')
        for i in note_counts:
            item=verdicts[PREFIX+i];note=item.get('note','').casefold()
            note_counts[i]['notes']+=1
            for category, terms in {
                'mentions_french':('french','français','francais'),
                'mentions_translation':('translat',),
                'mentions_generic_or_general':('generic','generalized','generalised','generalisation','generalization'),
                'mentions_nature':('nature','natural imagery'),
                'mentions_cliche':('cliché','cliche','cliched'),
            }.items():
                if any(term in note for term in terms):note_counts[i][category]+=1
            evidence=item.get('evidence') or []
            if any(isinstance(e.get('exact_quote'),str) and e['exact_quote'] and e['exact_quote'] in poem for e in evidence):
                note_counts[i]['at_least_one_verbatim_poem_quote']+=1
        row={'human':Fraction(y['mean']),'canonical':Fraction(str(x['cwr']['canonical'])),
             'full_confidence':Fraction(x['cwr']['confidence_projection']),
             'direct':Fraction(x['direct']),'image_only':group(q,IDS[:2]),'language_only':group(q,IDS[2:]),
             'image_confidence':group(q,IDS[:2],True)}
        for i in IDS:row[i]=group(q,[i])
        rows.append(row)
    results={i:stats(rows,i) for i in ['canonical','direct','image_only','language_only','image_confidence']+IDS}
    if results['canonical']['strict_pairs']!=162 or results['canonical']['correct']!=63 or results['direct']['correct']!=85:
        raise ValueError('Prior published comparison differs')
    same_image=[row for row in rows if row['image_only'] is not None and row['image_confidence'] is not None]
    matched={i:stats(same_image,i) for i in ['canonical','full_confidence','direct','image_only','image_confidence']}
    result={'policy':'french_criterion_diagnostic_v1','prediction_sha256':PRED,'reference_sha256':REF,'cases':19,
            'criterion_states':{i:dict(counts[i]) for i in IDS},
            'saved_note_literal_counts':{i:dict(note_counts[i]) for i in note_counts},'results':results,
            'matched_image_subset':matched,
            'limits':['Post-hoc criteria and aggregates selected after reader results; no heldout validation.',
                      'Subset scores reuse saved verdicts and weights, exclude unassessed leaves, and are not full CWR scores.',
                      'Imagination is broader than sensory imagery; shared poems and raters create dependent comparisons.',
                      'One source case is held and source survey-column mapping is inferred.']}
    data=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with a.output.open('xb') as f:f.write(data)
    print(json.dumps({'sha256':sha(data),'result':result},sort_keys=True))
if __name__=='__main__':main()
