"""Compare saved HANNA controls with the previously opened matched-ten panel."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace
import argparse, json, math, re, sys

parser=argparse.ArgumentParser()
parser.add_argument('--visualization-root',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
ROOT = args.visualization_root.resolve(strict=True)
MID = ROOT/'hanna-sol61-serial-20261130/hanna-matched10-fixed-midpoint-20261202'
sys.path.insert(0, str(MID))
import midpoint as m

captured, report, items, sources, reference_pin = m.preflight(SimpleNamespace(
    source_sha256='028bcb0ecb1d5cf61b41f8a14cab17e728e20442caa11d1d22f8f58328d03de0', references=m.REFERENCE))
refs = m.project_references(captured.read(m.REFERENCE, reference_pin), items)
models = {k:m.model_scalars(captured.read(*v['score']), captured.read(*v['terminal']), items[k]) for k,v in sources.items()}
base=ROOT/'reader-metric-source-20261211'
texts=json.loads(captured.read(base/'hanna-texts.json','d7f3bc84edca70a0c9f20a71b6a502e4167cbd0e7084a40cc0e91aee38a228c1'))
metrics=json.loads(captured.read(base/'hanna-metrics.json','396b4a17884bc62fb1d7ff00c7426187b5d25e54220767966018345bba792ca7'))
assert len(texts)==len(metrics)==1056
byhash=defaultdict(list)
for row in texts: byhash[sha256(row['content'].encode('utf8')).hexdigest()].append(row)
byid={r['story_id']:r for r in metrics}
assert len(byid)==1056
rows={}
for case,item in items.items():
    found=byhash[item['source_story_sha256']]
    assert len(found)==1
    t=found[0]; q=byid[t['story_id']]
    assert q['story_idx']==t['story_idx']
    feature=q['coherence_analysis']['local_coherence_embeddings']
    assert type(feature) in (float,int) and math.isfinite(feature)
    words=re.findall(r'\w+',t['content'].casefold())
    assert words
    rows[case]={'group':item['prompt_group_id'], 'composite':sum(refs[case].values(),Fraction())/6,
        'coherence':refs[case]['Coherence'], **models[case], 'length':Fraction(len(words)),
        'ttr':Fraction(len(set(words)),len(words)), 'adjacent_similarity':Fraction(str(feature))}
assert len(rows)==10
captured.stable()
methods=('cwr','compact','length','ttr','adjacent_similarity')
def sign(a,b): return (a>b)-(a<b)
def stats(pairs, ref):
    out={k:Counter() for k in methods}; ties=0
    for a,b in pairs:
        human=sign(rows[a][ref],rows[b][ref])
        if not human: ties+=1; continue
        for k in methods:
            d=sign(rows[a][k],rows[b][k])
            out[k]['tie' if not d else 'agree' if d==human else 'opposite']+=1
    return {'planned_pairs':len(pairs),'human_ties_excluded':ties,'strict_pairs':len(pairs)-ties,
       'methods':{k:{'agree':v['agree'],'tie':v['tie'],'opposite':v['opposite'],
       'credit':float(Fraction(2*v['agree']+v['tie'],2*(len(pairs)-ties))) if len(pairs)>ties else None} for k,v in out.items()}}
pairs=list(combinations(sorted(rows),2))
within=[(a,b) for a,b in pairs if rows[a]['group']==rows[b]['group']]
assert len(pairs)==45 and len(within)==3
def ranks(values):
    return [Fraction(1+sum(v<x for v in values))+Fraction(sum(v==x for v in values)-1,2) for x in values]
def spearman(x,y):
    a,b=ranks(x),ranks(y); am=sum(a)/len(a); bm=sum(b)/len(b)
    num=sum((u-am)*(v-bm) for u,v in zip(a,b))
    den=math.sqrt(float(sum((u-am)**2 for u in a)*sum((v-bm)**2 for v in b)))
    return float(num)/den if den else None
ordered=[rows[k] for k in sorted(rows)]
result={'policy':'hanna_matched10_saved_controls_v1','stories':10,'original_planned_stories':12,
 'prompt_groups':7,'same_prompt':{r:stats(within,r) for r in ('composite','coherence')},
 'all_pairs':{r:stats(pairs,r) for r in ('composite','coherence')},
 'spearman':{r:{k:spearman([v[k] for v in ordered],[v[r] for v in ordered]) for k in methods} for r in ('composite','coherence')},
 'length_words':{'minimum':int(min(r['length'] for r in ordered)),'maximum':int(max(r['length'] for r in ordered))},
 'endpoints':{k:{'exact_floor':sum(v[k]==low for v in ordered),'near_floor':sum(v[k]<=low+(high-low)/10 for v in ordered),
                 'exact_ceiling':sum(v[k]==high for v in ordered),'near_ceiling':sum(v[k]>=high-(high-low)/10 for v in ordered)}
              for k,low,high in (('cwr',Fraction(0),Fraction(100)),('compact',Fraction(1),Fraction(5)),
                                 ('composite',Fraction(1),Fraction(5)),('coherence',Fraction(1),Fraction(5)))},
 'unique_values':{k:len({r[k] for r in rows.values()}) for k in methods},
 'definition':'Length and TTR use casefolded Unicode regex word tokens; adjacent similarity is the previously saved local_coherence_embeddings feature. Higher is preferred for all three.',
 'limits':['Previously opened, availability-selected development cohort with 2/12 missing; shared stories, prompts and raters.',
 'Composite averages six different reader constructs; coherence is separate. All-pairs includes comparisons across prompts.',
 'CWR, compact and similarity use different contexts, constructs and scales. Text hash matches do not authenticate third-party metric execution.',
 'TTR is length-sensitive; none of the controls establishes literary quality or independent confirmation.']}
payload=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
output=args.output
with output.open('xb') as f:f.write(payload)
print(payload.decode())
