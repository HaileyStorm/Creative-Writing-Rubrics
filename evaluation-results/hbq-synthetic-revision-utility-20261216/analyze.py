"""Analyze a completely frozen, blinded synthetic revision pilot."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import statistics

ROOT=Path(__file__).resolve().parent
EDITOR_PLAN='01dbe0ecf014bf79741abd67d22bdcfc1510159203b517d8b177c0abbd756903'
CRITIC_PLAN='0ee91b5684d9b97a0e29e3da9610b12a26e1b785df57629eeafef3882573c853'
JUDGE_PLAN='ceaa45137b9c83b6947378daa865ce8830a4b94fe5e7f4e0dc9f0b2c01b44865'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,digest):
    raw=path.read_bytes()
    if sha(raw)!=digest:raise ValueError('Changed input: '+path.name)
    return json.loads(raw)
def distance(a,b):
    previous=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        current=[i]
        for j,y in enumerate(b,1):current.append(min(current[-1]+1,previous[j]+1,previous[j-1]+(x!=y)))
        previous=current
    return previous[-1]
def main():
    global ROOT
    parser=argparse.ArgumentParser();parser.add_argument('--judgment-freeze-sha256',required=True);parser.add_argument('--study-dir',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    ROOT=args.study_dir.resolve(strict=True)
    judgments=load(ROOT/'judgment-freeze.private.json',args.judgment_freeze_sha256)
    plan=load(ROOT/'prepared-judgments-v2'/'plan.json',JUDGE_PLAN)
    editors=load(ROOT/'editor-freeze.private.json',plan['editor_freeze_sha256'])
    editor_plan=load(ROOT/'prepared-editors-v1'/'plan.json',EDITOR_PLAN)
    critic_plan=load(ROOT/'prepared-critiques-v1'/'plan.json',CRITIC_PLAN)
    critiques=load(ROOT/'critique-freeze.private.json',editor_plan['critique_freeze_sha256'])
    if critiques.get('run_status')!='completed' or critiques.get('native_receipts_replayed')!=8:raise ValueError('Critique freeze differs')
    feedback_words={'cwr':[],'generic':[]};unchanged=Counter()
    for row in critiques['rows']:
        key='cwr' if row['arm']=='cwr_informed' else row['arm']
        if key not in feedback_words:raise ValueError('Unknown critique arm')
        feedback_words[key].append(len(row['feedback'].split()))
    if any(len(x)!=4 for x in feedback_words.values()):raise ValueError('Critique coverage differs')
    if (judgments.get('policy')!='synthetic_revision_judgments_freeze_v1' or judgments.get('run_status')!='completed' or
        judgments.get('native_receipts_replayed')!=4 or judgments.get('plan_sha256')!=JUDGE_PLAN or judgments.get('arm_map_opened') is not False or
        editors.get('plan_sha256')!=EDITOR_PLAN or editors.get('run_status')!='completed'):
        raise ValueError('Frozen evidence differs')
    # Arm mapping is opened only after independent model-facing judgments have been frozen.
    mapping=load(ROOT/'prepared-editors-v1'/'private-arm-map.json',editor_plan['arm_map_sha256'])
    arms={x['case']:x['cwr_label'] for x in mapping['mapping']}
    revisions={(x['case'],x['arm']):x['revision'] for x in editors['rows']}
    votes={(x['pair'],x['order']):x['choice'] for x in judgments['rows']}
    if set(arms)!=set(range(1,5)) or len(revisions)!=8 or len(votes)!=4:raise ValueError('Membership differs')
    exact={x['case'] for x in plan['identical_cases']};counts=Counter();individual=Counter();magnitudes={'cwr':[],'generic':[]};words={'cwr':[],'generic':[]};unchanged=Counter()
    for case in critic_plan['cases']:
        n=case['case'];label=arms[n]
        if label not in ('A','B'):raise ValueError('Unknown arm')
        original=(ROOT/'prepared-critiques-v1'/f'case-{n:02d}-original.txt').read_bytes()
        if sha(original)!=case['source_story_sha256']:raise ValueError('Original changed')
        original_words=original.decode('utf-8').split()
        if not original_words:raise ValueError('Empty original')
        cwr=revisions[(n,label)];generic=revisions[(n,'B' if label=='A' else 'A')]
        for arm,text in (('cwr',cwr),('generic',generic)):
            tokens=text.split();unchanged[arm]+=int(text==original.decode('utf-8'));magnitudes[arm].append(float(Fraction(distance(original_words,tokens),len(original_words))))
            words[arm].append(len(tokens))
        if n in exact:
            if cwr!=generic:raise ValueError('Exact-tie claim differs')
            counts['exact_identical_tie']+=1;continue
        outcomes=[]
        for order in ('ab','ba'):
            choice=votes[(n,order)]
            displayed=('A','B') if order=='ab' else ('B','A')
            if choice in ('TIE','CANNOT_ASSESS'):out=choice.lower()
            elif choice in ('A','B'):out='cwr' if displayed[0 if choice=='A' else 1]==label else 'generic'
            else:raise ValueError('Unexpected judgment')
            outcomes.append(out);individual[out]+=1
        if outcomes[0]==outcomes[1]:counts['both_'+outcomes[0]]+=1
        else:counts['order_disagreement']+=1
    if sum(counts.values())!=4 or len(exact)!=2:raise ValueError('Case accounting differs')
    signal=counts['both_cwr']>=3 and counts['both_generic']==0
    result={'policy':'synthetic_revision_utility_pilot_v2','planned_cases':4,'completed_cases':4,
            'exact_identical_ties':counts['exact_identical_tie'],'model_judged_distinct_cases':2,'model_judgments':4,
            'case_outcomes':dict(counts),'individual_order_judgments':dict(individual),
            'display_position_choices':dict(Counter(x['choice'] for x in judgments['rows'])),
            'unchanged_revisions_by_arm':dict(unchanged),
            'feedback_word_counts':{k:{'minimum':min(v),'median':statistics.median(v),'maximum':max(v)} for k,v in feedback_words.items()},
            'screen':'pass' if signal else 'fail','predeclared_screen':'at least three both-order CWR wins and zero both-order generic wins',
            'mean_word_count':{k:statistics.mean(v) for k,v in words.items()},
            'median_whitespace_token_edit_distance_ratio':{k:statistics.median(v) for k,v in magnitudes.items()},
            'judgment_freeze_sha256':args.judgment_freeze_sha256,'editor_freeze_sha256':plan['editor_freeze_sha256'],
            'limitations':['Four deliberately selected synthetic passages, after prior outcomes; no human labels.',
                           'Same model generated critiques and revisions and judged the results in separate calls.',
                           'Model judgment is not independent human preference or proof of literary improvement.',
                           'Identical revisions are deterministic ties; the outcome-informed amendment preceded model judging.',
                           'Two orders share source and revisions and are not independent observations.',
                           'Edit distance measures change magnitude, not quality or semantic fidelity.']}
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with args.output.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    print(json.dumps({'screen':result['screen'],'case_outcomes':result['case_outcomes'],'sha256':sha(raw)}))
if __name__=='__main__':main()
