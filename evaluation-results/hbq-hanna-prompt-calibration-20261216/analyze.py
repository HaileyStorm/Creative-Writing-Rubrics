"""Retrospective prompt-held-out calibration on the previously opened HANNA panel."""
from collections import defaultdict
from fractions import Fraction
import argparse
import hashlib
import json
from pathlib import Path
import random
import runpy
import sys

ap = argparse.ArgumentParser()
ap.add_argument('--visual-root', type=Path, required=True)
ap.add_argument('--freeze-file', type=Path, required=True)
ap.add_argument('--output', type=Path, required=True)
args = ap.parse_args()
v = args.visual_root
base = v / 'hanna-sol61-serial-20261130'
prior = base / 'hanna-balanced24-reference-analysis-20261201'
stage = base / 'hanna-reserve-balanced24-continuation-v2-20261201'
sha = lambda b: hashlib.sha256(b).hexdigest()
def read(path, pin):
    raw = path.read_bytes()
    if sha(raw) != pin: raise ValueError('Changed source: ' + path.name)
    return raw
source = prior / 'analyze.py'
read(source, 'e67bcbd87ea6731eb6428f5f8e846b5ff079a7c9e6bc1d37faf4cd509eb537dd')
read(prior/'byte_spans.py', 'a403e8c8b902a100d03ee0802ee5a3be2c74d34e8cfc4d7525e298e684d244d8')
sys.path.insert(0, str(prior))
m = runpy.run_path(str(source))
plan = m['metadata'](read(stage/'plan.json', m['PLAN_SHA']))
manifest = m['metadata'](read(base/'hanna-reserve50-payload-stage-20261201/payload-run-01/manifest.json', m['MANIFEST_SHA']))
gate = m['metadata'](read(stage/'readmission-gate-20261201.json', m['GATE_SHA']))
selected = m['validate_plan'](plan, manifest)
bindings = m['input_bindings'](read(base/'hanna-reserve50-input-stage-20261201/input-run-01/reserve50-inputs.json', m['INPUT_SHA']), selected)
cells = plan['cells']
terminal = {c['ordinal']:(stage/'study'/f"cell-{c['ordinal']:03d}"/'terminal.json').read_bytes() for c in cells}
gate_hash = m['verify_terminal_gate'](gate, cells, terminal)
pred = {c['ordinal']:m['project_prediction'](terminal[c['ordinal']], c) for c in cells}
targets = m['project_targets'](read(args.freeze_file, m['FREEZE_SHA']), bindings)
groups = defaultdict(list)
lookup = defaultdict(dict)
for c in cells:
    lookup[c['story_id']][c['arm']] = pred[c['ordinal']]['scores']
for story, binding in bindings.items():
    if set(lookup[story]) != {0, 1}: raise ValueError('Both original predictions required')
    groups[binding['prompt_group_id']].append((targets[story], lookup[story]))
if len(groups) != 24 or any(len(rows) != 2 for rows in groups.values()):
    raise ValueError('Complete prompt pairs required')

def median(values):
    vals = sorted(values)
    n = len(vals)
    return vals[n//2] if n % 2 else (vals[n//2-1]+vals[n//2])/2
def clip(value): return min(Fraction(5), max(Fraction(0), value))
dimensions = m['DIMENSIONS']
methods = ('baseline','child20','fixed_plus_one','trained_offset','trained_constant','fixed_three')
group_errors = {name:[] for name in methods}
group_wins = defaultdict(int)
orders = {name:defaultdict(int) for name in methods}
clipped_offset_values = 0
reference_ties = 0
for held, test in groups.items():
    train = [record for group, records in groups.items() if group != held for record in records]
    offsets = {d:median([ref[d]-scores[0][d] for ref,scores in train]) for d in dimensions}
    constants = {d:median([ref[d] for ref,_ in train]) for d in dimensions}
    fold_errors = {name:[] for name in methods}
    story_scores = []
    for ref, scores in test:
        estimates_by_method = {name:[] for name in methods}
        for d in dimensions:
            estimates = {'baseline':scores[0][d], 'child20':scores[1][d],
                         'fixed_plus_one':clip(scores[0][d]+1),
                         'trained_offset':clip(scores[0][d]+offsets[d]),
                         'trained_constant':constants[d], 'fixed_three':Fraction(3)}
            clipped_offset_values += not (0 <= scores[0][d]+offsets[d] <= 5)
            for name,value in estimates.items():
                fold_errors[name].append(abs(value-ref[d]))
                estimates_by_method[name].append(value)
        story_scores.append((sum(ref[d] for d in dimensions),
                             {name:sum(values) for name,values in estimates_by_method.items()}))
    direction = (story_scores[0][0] > story_scores[1][0]) - (story_scores[0][0] < story_scores[1][0])
    if not direction:
        reference_ties += 1
    else:
        for name in methods:
            a,b = story_scores[0][1][name],story_scores[1][1][name]
            order = (a>b)-(a<b)
            orders[name]['tie' if not order else 'agree' if order == direction else 'oppose'] += 1
    means = {name:sum(values, Fraction())/len(values) for name,values in fold_errors.items()}
    for name in methods: group_errors[name].append(means[name])
    for other in ('baseline','child20','fixed_plus_one','trained_constant','fixed_three'):
        diff = means['trained_offset']-means[other]
        group_wins[other+('_wins' if diff < 0 else '_ties' if diff == 0 else '_losses')] += 1
means = {name:sum(values, Fraction())/24 for name,values in group_errors.items()}
rng = random.Random(20261216)
bootstrap = {}
for other in ('baseline','child20','fixed_plus_one','trained_constant','fixed_three'):
    diffs = [group_errors['trained_offset'][i]-group_errors[other][i] for i in range(24)]
    sampled = sorted(float(sum((diffs[rng.randrange(24)] for _ in range(24)), Fraction())/24) for _ in range(3000))
    bootstrap[other] = {'difference':float(means['trained_offset']-means[other]),
                        'conditional_group_bootstrap_95':[sampled[74],sampled[2924]],
                        'wins':group_wins[other+'_wins'],'ties':group_wins[other+'_ties'],
                        'losses':group_wins[other+'_losses']}
out = {'policy':'hanna_prompt_held_out_offset_development_v1','stories':48,'prompt_groups':24,
       'dimensions':list(dimensions), 'training_stories_per_fold':46, 'test_stories_per_fold':2,
       'metric':'equal-prompt, equal-story, equal-dimension mean absolute error',
       'methods_mean_absolute_error':{name:float(means[name]) for name in methods},
       'strict_reference_composite_pairs':24-reference_ties, 'reference_composite_ties':reference_ties,
       'same_prompt_ordering':{name:{key:orders[name][key] for key in ('agree','tie','oppose')} for name in methods},
       'offset_clipped_dimension_values':clipped_offset_values,
       'offset_vs_other':bootstrap, 'reference_sha256':m['FREEZE_SHA'],
       'input_sha256':m['INPUT_SHA'], 'terminal_manifest_sha256':gate_hash,
       'limits':['Post-hoc analysis of previously opened development references, not prospective confirmation.',
                 'Each calibration fold uses other prompt groups from the same dataset; readers and training folds overlap.',
                 'Bootstrap resamples fixed held-out group errors; it does not refit folds or account for model selection.',
                 'Direct baseline and child20 are six-dimension judges, not canonical CWR.',
                 'Learned offsets and constants are local retrospective summaries, not an approved deployed judge.']}
data=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
with args.output.open('xb') as f:f.write(data)
print(json.dumps({'sha256':sha(data),'mae':out['methods_mean_absolute_error'],'differences':bootstrap},sort_keys=True))
