"""Post-hoc confidence projection on the saved matched poetry imagery judgments."""
import argparse
import sys
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random

parser=argparse.ArgumentParser()
parser.add_argument('--study-root',type=Path,required=True)
ROOT=parser.parse_args().study_root.resolve()
PINS={'predictions-combined-v1.private.json':'4166e29ade216899e7576541422f12d4de1826c1916a1af588989c57da09c4f5',
      'references-combined-v1.private.json':'c2551e3f5ad6b1de119f85aa91d4198dbd184ddda5499e7b5cc5decc66f93ff9',
      'aggregate-combined-v1.json':'7ab9bf6ac85113bf75982b46e4bf834c4a475912b5844127d13be98086bca400',
      'prepared-v1/manifest.private.json':'eb9f5856324f6b896c062c6040b3a9176dc0df2ef54e63a46efac15b549b8d69',
      'cwr-prepared-v1/plan.json':'3ff893eb84ddc1bdf5f85c871ede1107674f8692d25ff6f920f438d540e5710e'}
def sha(raw): return hashlib.sha256(raw).hexdigest()
def load(path,pin):
    raw=path.read_bytes()
    if sha(raw)!=pin: raise ValueError('Changed input: '+path.name)
    return json.loads(raw)
def sign(x): return (x>0)-(x<0)
def credit(direction,ref): return Fraction(1,2) if not direction else Fraction(int(direction==ref))
pred=load(ROOT/'predictions-combined-v1.private.json',PINS['predictions-combined-v1.private.json'])
refs=load(ROOT/'references-combined-v1.private.json',PINS['references-combined-v1.private.json'])
prior=load(ROOT/'aggregate-combined-v1.json',PINS['aggregate-combined-v1.json'])
prep=load(ROOT/'prepared-v1/manifest.private.json',PINS['prepared-v1/manifest.private.json'])
plan=load(ROOT/'cwr-prepared-v1/plan.json',PINS['cwr-prepared-v1/plan.json'])
by={(x['kind'],x.get('case',x.get('pair')),x.get('orientation')):x for x in pred['results']}
reference={x['case']:x for x in refs['aggregates']}
if len(by)!=len(pred['results']) or len(reference)!=len(refs['aggregates']):raise ValueError('Duplicate identities')
projection={};canonical={};states=Counter()
for (kind,case,orientation),row in by.items():
    if kind!='cwr':continue
    live='live-imagery-v1' if row['ordinal']<=6 else 'live-imagery-suffix-v1'
    cwd=ROOT/live/case/'cwr'
    score=load(cwd/'score.json',row['score_sha256'])
    seal=json.loads((cwd/'admitted.json').read_bytes())
    if (seal.get('ordinal')!=row['ordinal'] or seal.get('kind')!='cwr'
        or seal['seal']['score_sha256']!=row['score_sha256'] or score['status']!='SCORED'
        or score['hard_gate_status']!='VALID' or len(score['domains'])!=1):
        raise ValueError('Scored prediction identity differs')
    domain=score['domains'][0];questions=domain['questions']
    if (domain['domain_id']!='image' or [q['question_id'] for q in questions]!=plan['question_ids']
        or len(questions)!=6 or Fraction(str(domain['coverage']))<Fraction(88,100)):
        raise ValueError('Unexpected image domain or coverage')
    denominator=Fraction();positive=Fraction();projected=Fraction()
    for q in questions:
        state=q['verdict'];states[state]+=1
        if state in ('NOT_APPLICABLE','CANNOT_ASSESS'):continue
        if state not in ('YES','NO'):raise ValueError('Unexpected verdict')
        w=Fraction(str(q['weight']));c=Fraction(str(q['confidence']))
        if w<=0 or not 0<=c<=1:raise ValueError('Bad weight or confidence')
        denominator+=w;positive+=w*(state=='YES');projected+=w*(c if state=='YES' else 1-c)
    if not denominator:raise ValueError('No assessed weight')
    raw_score=100*positive/denominator
    if abs(float(raw_score)-float(row['score']))>0.000051 or score['final_score']['observed']!=row['score']:
        raise ValueError('Original domain score did not replay')
    canonical[case]=Fraction(str(row['score']))/100;projection[case]=projected/denominator
if len(projection)!=26:raise ValueError('Unexpected coverage')
rows=[]; counts=Counter();scalars={'canonical':[],'projection':[],'direct':[]}
for pair in prep['pairs']:
    if pair['pair'] not in refs['matched_pairs']:continue
    a,b=pair['first_case'],pair['second_case'];ra,rb=reference[a]['mean_exact'],reference[b]['mean_exact']
    if ra is None or rb is None:counts['missing_reference']+=1;continue
    reference_sign=sign(Fraction(ra)-Fraction(rb))
    if not reference_sign:counts['reference_ties']+=1;continue
    direction={
      'canonical':sign(canonical[a]-canonical[b]),
      'projection':sign(projection[a]-projection[b]),
      'direct':sign(Fraction(by[('direct',a,None)]['rating'])-Fraction(by[('direct',b,None)]['rating']))}
    ab={'A':1,'B':-1,'TIE':0}[by[('pair',pair['pair'],'ab')]['preference']]
    ba=-{'A':1,'B':-1,'TIE':0}[by[('pair',pair['pair'],'ba')]['preference']]
    item={m:credit(s,reference_sign) for m,s in direction.items()}
    item['pairwise']=(credit(ab,reference_sign)+credit(ba,reference_sign))/2
    for m,s in direction.items():
        counts[m+'_tie']+=int(not s)
        counts[m+'_correct']+=int(s==reference_sign)
        counts[m+'_wrong']+=int(s==-reference_sign)
    if direction['canonical']==0 and direction['projection']!=0:
        counts['resolved_correct']+=int(direction['projection']==reference_sign)
        counts['resolved_wrong']+=int(direction['projection']!=reference_sign)
    if direction['canonical']!=0 and direction['projection']!=direction['canonical']:
        counts['canonical_strict_changed']+=1
    for c in (a,b):
        scalars['canonical'].append(canonical[c]);scalars['projection'].append(projection[c])
        scalars['direct'].append((Fraction(by[('direct',c,None)]['rating'])-1)/6)
    rows.append(item)
n=len(rows)
if n!=prior['strict_matched_pairs'] or counts['reference_ties']!=prior['reference_ties']:
    raise ValueError('Matched denominator differs')
means={m:sum((r[m] for r in rows),Fraction())/n for m in ('canonical','projection','direct','pairwise')}
for m,prior_name in [('canonical','cwr'),('direct','direct'),('pairwise','candidate')]:
    if means[m]!=Fraction(prior['mean_credit'][prior_name]['exact']):raise ValueError('Original credit differs')
rng=random.Random(20261215);samples={k:[] for k in ('canonical','direct','pairwise')}
for _ in range(10000):
    sample=[rows[rng.randrange(n)] for i in range(n)]
    for m in samples:samples[m].append(float(sum((x['projection']-x[m] for x in sample),Fraction())/n))
intervals={}
for m,values in samples.items():
    values.sort();intervals[m]=[values[int((len(values)-1)*.025)],values[int((len(values)-1)*.975)]]
endpoints={m:{'n':len(v),'distinct':len(set(v)),'exact_floor':sum(x==0 for x in v),'near_floor':sum(x<=Fraction(1,10) for x in v),
              'exact_ceiling':sum(x==1 for x in v),'near_ceiling':sum(x>=Fraction(9,10) for x in v)} for m,v in scalars.items()}
result={'policy':'poetry_imagery_confidence_posthoc_v1','input_sha256':PINS,'strict_pairs':n,'counts':dict(counts),
        'mean_credit':{m:{'exact':str(v),'decimal':float(v)} for m,v in means.items()},
        'projection_minus':{m:{'exact':str(means['projection']-means[m]),'decimal':float(means['projection']-means[m])} for m in samples},
        'bootstrap':{'seed':20261215,'draws':10000,'unit':'matched_poem_pair','reader_means_fixed':True,'projection_minus':intervals},
        'matched_score_endpoints':endpoints,'verdict_state_counts_all_26_poems':dict(states),
        'method':'For assessed leaves, confidence for YES and 1-confidence for NO, weighted by original leaf weights and divided by assessed weight.',
        'limits':'Post-hoc after the same reference values were opened. Confidence is self-reported, not a calibrated probability. Selected pairs share readers; source, prompt, exposure and missing held pair limitations remain. Not a prospective confirmation or full-rubric result.'}
raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
sys.stdout.buffer.write(raw)
