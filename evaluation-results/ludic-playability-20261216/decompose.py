"""Post-hoc matched ranking and criterion-state diagnostic; exports aggregates only."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import itertools
import json
import os
from pathlib import Path

PINS={'predictions-freeze-v1.json':'365862f2e43124bb6c22cda39cc7e0a271f29017e69ca07f6d74fe84291f5c3f',
      'reference-projection-v1.json':'b1cb0785617f1b42692f616f4c60f4a6932751b7f75557e13b5a5b487595cf82',
      'aggregate-v1.json':'d4b0c6b776498f0d12c97f03afc10b7947753469eb404a5f2b7a19991947848d'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(root,name):
    raw=(root/name).read_bytes()
    if sha(raw)!=PINS[name]:raise ValueError('Input differs: '+name)
    return json.loads(raw)
def sign(a,b):return (a>b)-(a<b)
def classify(predicted,reference):return 'correct' if predicted==reference else 'tie' if predicted==0 else 'wrong'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--research-root',type=Path,required=True);parser.add_argument('--run-root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();root=args.research_root;run=args.run_root
    predictions=load(root,'predictions-freeze-v1.json');refs=load(root,'reference-projection-v1.json');aggregate=load(root,'aggregate-v1.json')
    ref={row['item_id']:row for row in refs['cases']}
    rows=[];criteria={};states={'YES','NO','NOT_APPLICABLE','CANNOT_ASSESS'}
    for item in predictions['cases']:
        r=ref[item['item_id']]
        if r['reference_state']!='eligible':continue
        values=[item['canonical'],item['confidence_fraction'],item['direct'],r['author_lpi'],item['word_count']]
        if any(v is None for v in values):continue
        case_dir=run/f"case-{item['case']:03d}"
        completed=json.loads((case_dir/'completed.json').read_bytes())
        if completed.get('case')!=item['case'] or completed['cwr']['score_sha256']!=item['score_sha256']:
            raise ValueError('Completion record differs from freeze')
        if sha((case_dir/'cwr'/'score.json').read_bytes())!=item['score_sha256']:
            raise ValueError('Score bytes differ from freeze')
        case=case_dir/'cwr'/'verdicts.jsonl'
        raw=case.read_bytes()
        if sha(raw)!=completed['cwr']['verdicts_sha256']:raise ValueError('Completion verdict bytes differ')
        verdicts=[json.loads(line) for line in raw.splitlines() if line.strip()]
        if len(verdicts)!=9 or len({v['question_id'] for v in verdicts})!=9:raise ValueError('Question inventory differs')
        for v in verdicts:
            if v['verdict'] not in states:raise ValueError('Unexpected verdict')
            criteria.setdefault(v['question_id'],Counter())[v['verdict']]+=1
        rows.append({'human':Fraction(r['overall_mean_fraction']),'canonical':Fraction(str(values[0])),
                     'confidence':Fraction(values[1]),'direct':Fraction(values[2]),
                     'lpi':Fraction(str(values[3])),'words':Fraction(values[4])})
    if len(rows)!=33 or len(criteria)!=9 or any(sum(v.values())!=33 for v in criteria.values()):raise ValueError('Coverage differs')
    cross={name:Counter() for name in ('confidence','direct','lpi','words')};strict=reference_ties=0
    for a,b in itertools.combinations(rows,2):
        h=sign(a['human'],b['human'])
        if not h:reference_ties+=1;continue
        strict+=1;baseline=classify(sign(a['canonical'],b['canonical']),h)
        for name in cross:
            alternative=classify(sign(a[name],b[name]),h)
            cross[name][baseline+'__'+alternative]+=1
    if strict!=498 or reference_ties!=30:raise ValueError('Reference partition differs')
    for name in ('canonical','confidence','direct','lpi'):
        actual=Counter()
        for a,b in itertools.combinations(rows,2):
            h=sign(a['human'],b['human'])
            if h:actual[classify(sign(a[name],b[name]),h)]+=1
        source=aggregate['methods'][name]
        if any(actual[k]!=source[k] for k in ('correct','tie','wrong')):raise ValueError('Published partition differs')
    result={'policy':'ludic_posthoc_error_decomposition_v1','frozen_inputs':PINS,'matched_cases':len(rows),
            'strict_pairs':strict,'reference_ties':reference_ties,
            'canonical_by_alternative':{k:dict(sorted(v.items())) for k,v in cross.items()},
            'criterion_state_counts':{k:dict(sorted(v.items())) for k,v in sorted(criteria.items())},
            'limitations':'Post-hoc descriptive analysis of previously exposed ratings and judgments. Pairs share cases and raters may overlap. Criteria are character-sheet checks, not direct playability measurements. No independent confirmation or causal attribution.'}
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with args.output.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    print(json.dumps({'sha256':sha(raw),'matched':len(rows),'strict_pairs':strict,'criterion_count':len(criteria)}))
if __name__=='__main__':main()
