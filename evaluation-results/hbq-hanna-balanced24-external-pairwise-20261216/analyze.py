"""Reproduce a matched retrospective comparison from retained, private inputs."""
from collections import Counter, defaultdict
from fractions import Fraction
import argparse, hashlib, json, random, runpy, sys
from pathlib import Path

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--visual-root', type=Path, required=True)
ap.add_argument('--research-root', type=Path, required=True)
ap.add_argument('--freeze-file', type=Path, required=True)
ap.add_argument('--output', type=Path, required=True)
args = ap.parse_args()
sha = lambda b: hashlib.sha256(b).hexdigest()
def read(path, pin):
    raw = path.read_bytes()
    if sha(raw) != pin: raise ValueError('Source differs: ' + path.name)
    return raw

V=args.visual_root; root=args.research_root
base=V/'hanna-sol61-serial-20261130'
prior=base/'hanna-balanced24-reference-analysis-20261201'
stage=base/'hanna-reserve-balanced24-continuation-v2-20261201'
read(prior/'analyze.py','e67bcbd87ea6731eb6428f5f8e846b5ff079a7c9e6bc1d37faf4cd509eb537dd')
read(prior/'byte_spans.py','a403e8c8b902a100d03ee0802ee5a3be2c74d34e8cfc4d7525e298e684d244d8')
sys.path.insert(0,str(prior)); m=runpy.run_path(str(prior/'analyze.py'))
plan=m['metadata'](read(stage/'plan.json',m['PLAN_SHA']))
manifest=m['metadata'](read(base/'hanna-reserve50-payload-stage-20261201/payload-run-01/manifest.json',m['MANIFEST_SHA']))
gate=m['metadata'](read(stage/'readmission-gate-20261201.json',m['GATE_SHA']))
selected=m['validate_plan'](plan,manifest)
bindings=m['input_bindings'](read(base/'hanna-reserve50-input-stage-20261201/input-run-01/reserve50-inputs.json',m['INPUT_SHA']),selected)
cells=plan['cells']; terminal={c['ordinal']:(stage/'study'/f"cell-{c['ordinal']:03d}"/'terminal.json').read_bytes() for c in cells}
m['verify_terminal_gate'](gate,cells,terminal)
pred={c['ordinal']:m['project_prediction'](terminal[c['ordinal']],c) for c in cells}
targets=m['project_targets'](read(args.freeze_file,m['FREEZE_SHA']),bindings)
scores=defaultdict(dict)
for c in cells: scores[c['story_id']][c['arm']]=pred[c['ordinal']]['scores']
if len(scores)!=48 or any(set(v)!={0,1} for v in scores.values()): raise ValueError('Incomplete original scores')
selection=json.loads(read(root/'selected-pairs.private.json','99715984acdcf98605304889764158fc54e4fa4d5223609bc99c73471587e835'))
if len(selection['pairs'])!=24: raise ValueError('Pair selection differs')

# Verify that a source prompt/generator identifies exactly one original story.
raw=read(V/'hanna-thirdparty-20261215/original-hanna-annotations.private.csv','ef59054d27fa32def06cfdc57243b1dd09c7e71f40b6d9d43fecfbf60e59026b')
def records(data):
    start=0; fields=[]; quoted=False; i=0
    while i<len(data):
        c=data[i]
        if c==34:
            if quoted and i+1<len(data) and data[i+1]==34: i+=2; continue
            quoted=not quoted
        elif not quoted and c in (44,10):
            end=i-(c==10 and i>start and data[i-1]==13); fields.append((start,end)); start=i+1
            if c==10: yield fields; fields=[]
        i+=1
    if quoted: raise ValueError('Unterminated CSV')
    if fields or start<len(data): fields.append((start,len(data))); yield fields
def field(data,span):
    b=data[span[0]:span[1]]
    if b.startswith(b'"'):
        if not b.endswith(b'"'): raise ValueError('Bad CSV field')
        b=b[1:-1].replace(b'""',b'"')
    return b.decode('utf-8')
expected={(x['prompt'],x['model']):x['story_id'] for pair in selection['pairs'] for x in pair}
if len(expected)!=48: raise ValueError('Ambiguous selected prompt/model')
found=defaultdict(set); it=iter(records(raw)); header=[field(raw,s).lstrip('\ufeff') for s in next(it)]
indices={k:header.index(k) for k in ('Story ID','Prompt','Model')}; total=0
for spans in it:
    total+=1
    if len(spans)!=len(header): raise ValueError('Bad CSV row')
    key=(field(raw,spans[indices['Prompt']]),field(raw,spans[indices['Model']]))
    if key in expected: found[key].add(field(raw,spans[indices['Story ID']]))
if total!=3168 or any(found[k]!={sid} for k,sid in expected.items()): raise ValueError('Source pair identity is not unique')

workers={'w_gemini-pro-analyze-rate','w_gemini-pro-rate-explain','w_gemini-pro-score-only',
         'w_gpt-3.5-turbo-0125','w_gpt-3.5-turbo-0125-analyze-rate','w_gpt3.5_rate_explain'}
filepins=json.loads((root/'pair-manifest.json').read_bytes())
counts={n:Counter() for n in ('baseline','child20',*sorted(workers))}
allcounts={n:Counter() for n in ('baseline','child20')}; values={n:[] for n in counts}
scalar={n:[] for n in ('baseline','child20')}
human_ties=0; disagreements=0; matched=0
dimensions=m['DIMENSIONS']; sign=lambda a,b:(a>b)-(a<b)
for number,pair in enumerate(selection['pairs'],1):
    a,b=pair; aid,bid=a['story_id'],b['story_id']
    if bindings[aid]['prompt_group_id']!=bindings[bid]['prompt_group_id']: raise ValueError('Prompt mismatch')
    reference=sign(sum(targets[aid][d] for d in dimensions),sum(targets[bid][d] for d in dimensions))
    if not reference: human_ties+=1; continue
    orientations={name:sign(sum(scores[aid][arm][d] for d in dimensions),sum(scores[bid][arm][d] for d in dimensions)) for arm,name in enumerate(('baseline','child20'))}
    for name,predicted in orientations.items(): allcounts[name]['tie' if not predicted else 'agree' if predicted==reference else 'opposite']+=1
    key=f'{number:02}'
    if key not in filepins: continue
    record=json.loads(read(root/f'pair-{key}.private.json',filepins[key])); rows=record['matched']
    if record['pair']!=number or record['other_pair_labels_decoded'] is not False or len(rows)!=6 or {r['worker'] for r in rows}!=workers or len({r['task'] for r in rows})!=1: raise ValueError('Evaluator inventory differs')
    def orient(row,key):
        if {row['generator_1'],row['generator_2']}!={a['model'],b['model']} or type(row[key]) is not int or row[key] not in (0,1): raise ValueError('Evaluator identity differs')
        return 1 if row['generator_1' if row[key]==0 else 'generator_2']==a['model'] else -1
    human={orient(row,'human_label') for row in rows}
    if len(human)!=1: raise ValueError('Third-party reference labels differ')
    if next(iter(human))!=reference: disagreements+=1
    for row in rows: orientations[row['worker']]=orient(row,'llm_label')
    matched+=1
    for arm,name in enumerate(('baseline','child20')):
        scalar[name].extend((sum(scores[aid][arm][d] for d in dimensions),sum(scores[bid][arm][d] for d in dimensions)))
    for name,predicted in orientations.items():
        outcome='tie' if not predicted else 'agree' if predicted==reference else 'opposite'
        counts[name][outcome]+=1
        values[name].append(Fraction(1) if outcome=='agree' else Fraction(1,2) if outcome=='tie' else Fraction())

if human_ties or sum(allcounts['baseline'].values())!=24: raise ValueError('Unexpected original reference geometry')
if (allcounts['baseline']['agree'],allcounts['baseline']['tie'],allcounts['baseline']['opposite'])!=(11,5,8) or (allcounts['child20']['agree'],allcounts['child20']['tie'],allcounts['child20']['opposite'])!=(11,0,13): raise ValueError('Original aggregate check failed')
if matched!=len(filepins): raise ValueError('Matched coverage differs')
rng=random.Random(20261216); boot={}
for name in ['child20',*sorted(workers)]:
    diffs=[values[name][i]-values['baseline'][i] for i in range(matched)]
    sampled=sorted(float(sum((diffs[rng.randrange(matched)] for _ in range(matched)),Fraction())/matched) for _ in range(3000))
    boot[name]=[sampled[74],sampled[2924]]
def project(c):
    n=sum(c.values()); return {'agree':c['agree'],'tie':c['tie'],'opposite':c['opposite'],'n':n,'half_tie_credit':float(Fraction(2*c['agree']+c['tie'],2*n)) if n else None}
result={'policy':'hanna_balanced24_external_pairwise_development_v1','planned_pairs':24,'source_identity_unique':True,
        'matched_pairs':matched,'unmatched_pairs':24-matched,'human_composite_ties_excluded':human_ties,
        'third_party_human_direction_disagreements':disagreements,'all_original_pairs':{k:project(v) for k,v in allcounts.items()},
        'matched_methods':{k:project(v) for k,v in counts.items()},'paired_bootstrap_difference_vs_baseline_95pct':boot,
        'matched_scalar_composites':{k:{'n':len(v),'minimum':float(min(v)),'maximum':float(max(v)),
                                  'floor':sum(x==0 for x in v),'near_floor_le_3':sum(x<=3 for x in v),
                                  'ceiling':sum(x==30 for x in v),'near_ceiling_ge_27':sum(x>=27 for x in v)} for k,v in scalar.items()},
        'bootstrap_resamples':3000,'bootstrap_unit':'prompt pair','source_pair_record_sha256':filepins,
        'selection_sha256':'99715984acdcf98605304889764158fc54e4fa4d5223609bc99c73471587e835',
        'original_source_sha256':'ef59054d27fa32def06cfdc57243b1dd09c7e71f40b6d9d43fecfbf60e59026b',
        'limitations':['Retrospective convenience subset; existing opened reader references, not independent confirmation.',
                       'Third-party labels have different model, prompts and pairwise presentation; exact text/model execution is not independently authenticated.',
                       'External labels are binary and ties are randomly broken; they do not reveal the true tie rate or score floor/ceiling.',
                       'Bootstrap resamples prompt pairs, not individual raters; uncertainty omits model and human annotation variability.'],
        'provider_inference_performed':False}
payload=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
with args.output.open('xb') as f: f.write(payload)
print(json.dumps({'sha256':sha(payload),'matched':matched,'disagreements':disagreements,'methods':result['matched_methods']}))
