"""Reproduce reader agreement from the study's locally supplied public files."""
import argparse, csv, hashlib, json, math, statistics
from collections import Counter
from itertools import combinations
from pathlib import Path

REV='18a6479654a8cf86b52de29b92c85c00ca62b5a3'
SEED='cwr-arabic-poetry-development-pilot-20261210-v1'
FILES={'constrained_tashkeel_v2.json':'ca854498afff2f99c5da4ba796b6ce5de2fb286e814e3e4c27d48145e8e2521b',
       'human_ratings/rater_A.csv':'dcfb76a682fcb3d7d706c2f2416efe7f516b7cf011bc5d7551f120129c7a29a5',
       'human_ratings/rater_B.csv':'c62e2a0271ac23fcd31489cc48e2928372e58db761a14218064e16b5b242bdae'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(root,name):
    raw=(root/name).read_bytes()
    if sha(raw)!=FILES[name]:raise ValueError('Source hash differs: '+name)
    return raw
def number(text):
    try:x=float(text)
    except (TypeError,ValueError):return None
    return x if math.isfinite(x) else None
def ranks(xs):
    ordered=sorted(range(len(xs)),key=xs.__getitem__); out=[0.0]*len(xs);i=0
    while i<len(xs):
        j=i+1
        while j<len(xs) and xs[ordered[j]]==xs[ordered[i]]:j+=1
        for k in ordered[i:j]:out[k]=(i+j-1)/2
        i=j
    return out
def spearman(x,y):
    if len(x)<3:return None
    x,y=ranks(x),ranks(y);xm,ym=statistics.mean(x),statistics.mean(y)
    den=math.sqrt(sum((a-xm)**2 for a in x)*sum((b-ym)**2 for b in y))
    return sum((a-xm)*(b-ym) for a,b in zip(x,y))/den if den else None
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source_directory',type=Path);args=p.parse_args()
    root=args.source_directory
    ids=[str(row['id']) for row in json.loads(read(root,'constrained_tashkeel_v2.json'))['items']]
    if len(ids)!=30 or len(set(ids))!=30:raise ValueError('Unexpected prompt IDs')
    excluded=set(sorted(ids,key=lambda x:sha((SEED+'\0'+x).encode()))[:5])
    data={}
    for label in ('A','B'):
        rows=csv.DictReader(read(root,f'human_ratings/rater_{label}.csv').decode('utf-8-sig').splitlines())
        data[label]={}
        for row in rows:
            if row['prompt'] in excluded:continue
            key=(row['prompt'],row['system'])
            if key in data[label]:raise ValueError('Duplicate rating key')
            data[label][key]={d:number(row[d]) for d in ('overall','quality')}
    if set(data['A'])!=set(data['B']):raise ValueError('Rater membership differs')
    fine={'allam_free','allam_constrained','jais_constrained'};hosted={'gpt61sol','claudefable52'}
    keys=sorted(data['A']);results={}
    for group,systems in [('all',fine|hosted),('fine_tuned',fine),('hosted',hosted)]:
        selected=[k for k in keys if k[1] in systems];dimensions={}
        for dim in ('quality','overall'):
            values=[(data['A'][k][dim],data['B'][k][dim]) for k in selected if data['A'][k][dim] is not None and data['B'][k][dim] is not None]
            tally=Counter();n=0
            for a,b in combinations(selected,2):
                if a[0]!=b[0]:continue
                n+=1;a1,a2=data['A'][a][dim],data['A'][b][dim];b1,b2=data['B'][a][dim],data['B'][b][dim]
                if None in (a1,a2,b1,b2):tally['missing']+=1;continue
                x=(a1>a2)-(a1<a2);y=(b1>b2)-(b1<b2)
                if x==y==0:tally['both_tied']+=1
                elif x==0:tally['A_tied']+=1
                elif y==0:tally['B_tied']+=1
                elif x==y:tally['concordant']+=1
                else:tally['discordant']+=1
            dimensions[dim]={'n':len(values),'spearman':spearman([a for a,_ in values],[b for _,b in values]),
                             'within_prompt_potential_pairs':n,'within_prompt_pairs':dict(tally)}
        results[group]={'cases':len(selected),'dimensions':dimensions}
    print(json.dumps({'source_revision':REV,'excluded_pilot_prompt_groups':len(excluded),
                      'retained_prompt_groups':len({x[0] for x in keys}),'results':results},sort_keys=True,indent=2,allow_nan=False))
if __name__=='__main__':main()
