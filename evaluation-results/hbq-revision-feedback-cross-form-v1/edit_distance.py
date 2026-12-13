"""Recount edit magnitude and saved dispositions without emitting source prose."""
from collections import Counter
import hashlib, json, statistics, sys
from pathlib import Path

PINS = {'revision-plan-v3.json':'8b1e9727f6733ed87cc2afb4980a68fb8207de44f9c71f0b6117a3743525df76',
        'revision-freeze-v1.json':'0dfcc3650918e8db45915b5f4efdd9886eab5e54704b70017d2a0e22510d2926',
        'comparison-analysis-v2.json':'b4df4846433047846f409664315c974232102e9d69ebcea5492b94111329f268',
        'comparison-plan-v2.json':'37b552a2245f6f14ab61cd85a31ff9eda96144f68c6ecd7a88f635b6064f02a8'}
def distance(a,b):
    if len(a)>len(b): a,b=b,a
    prev=list(range(len(a)+1))
    for j,y in enumerate(b,1):
        cur=[j]
        for i,x in enumerate(a,1): cur.append(min(cur[-1]+1,prev[i]+1,prev[i-1]+(x!=y)))
        prev=cur
    return prev[-1]
def main():
    if len(sys.argv)!=3: raise SystemExit('usage: python edit_distance.py PRIVATE_STUDY_DIR NEW_OUTPUT.json')
    root=Path(sys.argv[1]); vals={}
    for name,expected in PINS.items():
        raw=(root/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=expected: raise ValueError('source mismatch '+name)
        vals[name]=json.loads(raw)
    plan=vals['revision-plan-v3.json']; freeze=vals['revision-freeze-v1.json']; comp=vals['comparison-analysis-v2.json']; cp=vals['comparison-plan-v2.json']
    if freeze['plan_sha256']!=PINS['revision-plan-v3.json'] or cp['revision_freeze_sha256']!=PINS['revision-freeze-v1.json'] or comp['plan_sha256']!=PINS['comparison-plan-v2.json']:
        raise ValueError('bindings differ')
    if freeze['complete_pairs']!=6 or comp['completed_requests']!=12 or (comp['original_a'],comp['original_b'])!=('generic','cwr_derived'):
        raise ValueError('study incomplete')
    cases=freeze['cases_private']; requests=plan['requests']
    if set(cases)!=set(map(str,range(1,7))) or len(requests)!=12: raise ValueError('case inventory differs')
    groups=Counter(); joint={'overall':Counter(),'voice':Counter()}; ratios={'generic':[], 'cwr_derived':[]}
    for case, row in cases.items():
        raw=Path(row['source_path']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=row['source_sha256']: raise ValueError('source changed')
        original=raw.decode('utf-8').split()
        if not original: raise ValueError('empty original')
        ds={}
        for condition in ratios:
            item=row[condition]
            matches=[r for r in requests if str(r['case'])==case and r['condition']==condition]
            if len(matches)!=1: raise ValueError('request mismatch')
            r=matches[0]
            if (r['source_sha256']!=row['source_sha256'] or r['ordinal']!=item['request_ordinal'] or r['prompt_sha256']!=item['prompt_sha256']): raise ValueError('request binding mismatch')
            text=item['text']
            if hashlib.sha256(text.encode('utf-8')).hexdigest()!=item['sha256']: raise ValueError('revision changed')
            ds[condition]=distance(original,text.split()); ratios[condition].append(ds[condition]/len(original))
        relation='cwr_less' if ds['cwr_derived']<ds['generic'] else 'generic_less' if ds['generic']<ds['cwr_derived'] else 'equal'
        groups[relation]+=1
        for axis in joint:
            disposition=comp['dispositions_private'][case][axis]
            if disposition not in ('ORIGINAL_A','ORIGINAL_B','TIE','ORDER_DISCORDANT','CANNOT_ASSESS'): raise ValueError('bad disposition')
            joint[axis][relation+'__'+disposition]+=1
    result={'policy':'revision_feedback_token_edit_sensitivity_v1','inputs_sha256':PINS,'roots':len(cases),
            'edit_distance':'case-sensitive whitespace-token Levenshtein; punctuation stays attached; whitespace differences ignored',
            'edit_count_relation':dict(groups),'median_distance_over_original_tokens':{k:statistics.median(v) for k,v in ratios.items()},
            'joint_dispositions':{k:dict(v) for k,v in joint.items()},
            'limits':'Post-hoc six selected AI-generated roots, judged by the same model; dependent, not causal or human validation. Edit distance is not proportion of words replaced or semantic preservation.'}
    with Path(sys.argv[2]).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(result,f,indent=2,sort_keys=True,allow_nan=False); f.write('\n')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__': main()
