"""Compare saved Qwen and GPT results on already-opened HANNA stories."""
from collections import Counter, defaultdict
from fractions import Fraction
import argparse
import hashlib
import json
import itertools
import math
from pathlib import Path
import random
import runpy
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--study-dir', type=Path, default=Path(__file__).resolve().parent)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--freeze-file', type=Path, required=True)
args = parser.parse_args()
root = args.study_dir.resolve(strict=True)
vis = root.parent
base = vis / 'hanna-sol61-serial-20261130'
prior = base / 'hanna-balanced24-reference-analysis-20261201'
source = prior / 'analyze.py'
assert hashlib.sha256(source.read_bytes()).hexdigest() == 'e67bcbd87ea6731eb6428f5f8e846b5ff079a7c9e6bc1d37faf4cd509eb537dd'
assert hashlib.sha256((prior/'byte_spans.py').read_bytes()).hexdigest() == 'a403e8c8b902a100d03ee0802ee5a3be2c74d34e8cfc4d7525e298e684d244d8'
sys.path.insert(0, str(prior))
m = runpy.run_path(str(source))
sha = lambda b: hashlib.sha256(b).hexdigest()
read = lambda p, h: (lambda b: b if sha(b) == h else (_ for _ in ()).throw(ValueError('changed input')))(p.read_bytes())
stage = base / 'hanna-reserve-balanced24-continuation-v2-20261201'
plan = m['metadata'](read(stage/'plan.json', m['PLAN_SHA']))
manifest = m['metadata'](read(base/'hanna-reserve50-payload-stage-20261201/payload-run-01/manifest.json', m['MANIFEST_SHA']))
gate = m['metadata'](read(stage/'readmission-gate-20261201.json', m['GATE_SHA']))
selected = m['validate_plan'](plan, manifest)
input_raw = read(base/'hanna-reserve50-input-stage-20261201/input-run-01/reserve50-inputs.json', m['INPUT_SHA'])
bindings = m['input_bindings'](input_raw, selected)
input_rows = {r['story_id']: r for r in json.loads(input_raw)['inputs'] if r['story_id'] in selected}
assert len(input_rows) == 48
by_hash = {}
for sid, row in input_rows.items():
    sh = sha(row['story'].encode('utf8'))
    assert sh == bindings[sid]['story_sha256'] and sha(row['prompt'].encode('utf8')) == bindings[sid]['prompt_sha256']
    assert sh not in by_hash
    by_hash[sh] = sid
raw = read(root/'qwen-ft-results.jsonl', '982ec97634a2e52234389b9fd159486c67a683dbba719a3bf5a47e6563366624')
assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == '565031e71ef771614c31f09e3d8c7ec144dc22a4'
decoder = json.JSONDecoder()
def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result: raise ValueError('duplicate external JSON key')
        result[key] = value
    return result
external = {}
for line in raw.splitlines():
    s = line.decode('utf8'); pos = 1; fields = []
    assert s.startswith('{')
    for key in ('Prompt', 'Story'):
        while s[pos].isspace(): pos += 1
        k, pos = decoder.raw_decode(s, pos); assert k == key
        while s[pos].isspace(): pos += 1
        assert s[pos] == ':'; pos += 1
        while s[pos].isspace(): pos += 1
        v, pos = decoder.raw_decode(s, pos); assert isinstance(v, str); fields.append(v)
        while s[pos].isspace(): pos += 1
        assert s[pos] == ','; pos += 1
    sid = by_hash.get(sha(fields[1].encode('utf8')))
    if sid is None: continue
    assert sid not in external and sha(fields[0].encode('utf8')) == bindings[sid]['prompt_sha256']
    # Only these previously evaluated exact inputs reach numeric decoding.
    external[sid] = json.loads(s, object_pairs_hook=unique, parse_float=Fraction, parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite')))
assert len(external) == 15
thirdparty = vis / 'hanna-thirdparty-20261215'
gpt_files = {
    'gpt_single': ('source-results-eval_single_reason_results_ft_4o.jsonl',
                   'db11a2d346e48981ec47b64314fda36349b4692b7264504dc7d746a3744e94a8'),
    'gpt_batch': ('source-results-eval_batch_results.jsonl',
                  'f4b80792638ce729d4d8243e3ebe47a0f0dc6ab71d900cf1d6a2cf07edc32284')
}
gpt, gpt_source_counts = {}, {}
for name, (filename, digest) in gpt_files.items():
    contents = read(thirdparty / filename, digest)
    found = {}
    for line in contents.splitlines():
        s = line.decode('utf8'); pos = 1; fields = []
        if not s.startswith('{'): raise ValueError('unexpected external row')
        for key in ('Prompt', 'Story'):
            while s[pos].isspace(): pos += 1
            k, pos = decoder.raw_decode(s, pos)
            if k != key: raise ValueError('external field order changed')
            while s[pos].isspace(): pos += 1
            if s[pos] != ':': raise ValueError('invalid field')
            pos += 1
            while s[pos].isspace(): pos += 1
            v, pos = decoder.raw_decode(s, pos)
            if not isinstance(v, str): raise ValueError('invalid identity')
            fields.append(v)
            while s[pos].isspace(): pos += 1
            if s[pos] != ',': raise ValueError('invalid row')
            pos += 1
        sid = by_hash.get(sha(fields[1].encode('utf8')))
        if sid not in external: continue
        if sid in found or sha(fields[0].encode('utf8')) != bindings[sid]['prompt_sha256']:
            raise ValueError('duplicate or mismatched external identity')
        # Only the previously opened matching 15 stories are numerically decoded.
        found[sid] = json.loads(s, object_pairs_hook=unique, parse_float=Fraction,
            parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite')))
    gpt[name] = found
    gpt_source_counts[name] = len(found)
cells = plan['cells']
terminals = {c['ordinal']: (stage/'study'/f"cell-{c['ordinal']:03d}"/'terminal.json').read_bytes() for c in cells}
gate_hash = m['verify_terminal_gate'](gate, cells, terminals)
pred = {c['ordinal']: m['project_prediction'](terminals[c['ordinal']], c) for c in cells if c['story_id'] in external}
freeze = read(args.freeze_file, m['FREEZE_SHA'])
targets = m['project_targets'](freeze, bindings)  # These same 48 were previously opened.
dims = m['DIMENSIONS']; rows = []; zero_or_invalid = 0; external_ref_differences = []
missing_or_invalid = Counter()
for sid, ext in external.items():
    vals = []
    for d in dims:
        x = ext['qwen_'+d]
        if type(x) not in (int, Fraction) or not 1 <= x <= 5:
            vals = []; break
        vals.append(Fraction(x))
    if not vals:
        zero_or_invalid += 1; continue
    new_scores = {}
    for name, source in gpt.items():
        if sid not in source:
            missing_or_invalid[name + '_missing'] += 1
            continue
        g = source[sid]
        scores = [g.get('gpt_' + d) for d in dims]
        if any(type(x) not in (int, Fraction) or not 1 <= x <= 5 for x in scores):
            missing_or_invalid[name + '_invalid'] += 1
            continue
        new_scores[name] = dict(zip(dims, map(Fraction, scores)))
        for d in dims:
            if abs(Fraction(g['human_' + d]) - targets[sid][d]) > Fraction(1, 20000):
                raise ValueError('external human reference disagreement')
    if len(new_scores) != len(gpt_files):
        continue
    for d in dims:
        x = ext['human_'+d]
        assert type(x) in (int, Fraction)
        external_ref_differences.append(abs(Fraction(x) - targets[sid][d]))
    row = {'group': bindings[sid]['prompt_group_id'], 'target': targets[sid],
           'qwen': dict(zip(dims, vals)), 'fixed_3': {d: Fraction(3) for d in dims}, 'baseline': None, 'child20': None}
    row.update(new_scores)
    for c in cells:
        if c['story_id'] == sid:
            row['baseline' if c['arm'] == 0 else 'child20'] = pred[c['ordinal']]['scores']
    assert row['baseline'] is not None and row['child20'] is not None
    row['baseline_plus_one'] = {d: min(Fraction(5), max(Fraction(1), row['baseline'][d] + 1)) for d in dims}
    rows.append(row)
if not rows or len(rows) + zero_or_invalid > 15: raise ValueError('invalid common sample')
groups = defaultdict(list)
for r in rows: groups[r['group']].append(r)
arms = ('baseline', 'baseline_plus_one', 'child20', 'qwen', 'gpt_single', 'gpt_batch', 'fixed_3')
dim_mae = {}
for arm in arms:
    dim_mae[arm] = {d: float(sum((sum((abs(r[arm][d]-r['target'][d]) for r in items), Fraction())/len(items)
                                   for items in groups.values()), Fraction()) / len(groups)) for d in dims}
overall = {arm: sum(dim_mae[arm].values()) / 6 for arm in arms}
def composite(row, key):
    return sum((row[key][d] for d in dims), Fraction()) / len(dims)
def pair_summary(same_group):
    partitions = {a: Counter() for a in arms}; human_ties = 0; planned = 0
    for left, right in itertools.combinations(rows, 2):
        if same_group and left['group'] != right['group']:
            continue
        planned += 1
        h = composite(left, 'target') - composite(right, 'target')
        if h == 0:
            human_ties += 1
            continue
        for arm in arms:
            p = composite(left, arm) - composite(right, arm)
            partitions[arm]['tie' if p == 0 else 'agree' if p*h > 0 else 'oppose'] += 1
    n = planned - human_ties
    return {'planned_pairs': planned, 'human_ties': human_ties, 'strict_pairs': n,
            'methods': {a: {'agree': partitions[a]['agree'], 'tie': partitions[a]['tie'],
                            'oppose': partitions[a]['oppose'],
                            'credit': float(Fraction(2*partitions[a]['agree']+partitions[a]['tie'], 2*n)) if n else None}
                        for a in arms}}
group_mae = [{a: sum((sum((abs(r[a][d]-r['target'][d]) for d in dims), Fraction())/len(dims)
                            for r in items), Fraction())/len(items) for a in arms} for items in groups.values()]
rng = random.Random(20261216)
boot = {(a, b): [] for a in ('qwen', 'gpt_single', 'gpt_batch')
        for b in ('baseline_plus_one', 'child20', 'fixed_3', 'qwen', 'gpt_batch') if a != b}
for _ in range(2000):
    selected_groups = [group_mae[rng.randrange(len(group_mae))] for _ in group_mae]
    for method, comparator in boot:
        boot[(method, comparator)].append(float(sum((g[method]-g[comparator] for g in selected_groups), Fraction())/len(selected_groups)))
intervals = {}
for (method, comparator), values in boot.items():
    values.sort()
    intervals[method + '_minus_' + comparator] = [values[int(.025*(len(values)-1))], values[int(.975*(len(values)-1))]]
endpoints = {}
for arm in arms:
    lo = 0 if arm in ('baseline', 'child20') else 1
    hi = 5
    points = [r[arm][d] for r in rows for d in dims]
    width = Fraction(hi-lo, 10)
    endpoints[arm] = {'available':len(points),'scale_min':lo,'scale_max':hi,
                      'floor':sum(v == lo for v in points),'near_floor':sum(v <= lo+width for v in points),
                      'ceiling':sum(v == hi for v in points),'near_ceiling':sum(v >= hi-width for v in points)}
out = {'policy':'hanna_external_gpt_qwen_matched_development_v1','planned_balanced_stories':48,
       'external_records':len(raw.splitlines()),'exact_prompt_and_story_matches':len(external),
       'common_complete_stories':len(rows),'all_six_qwen_scores_usable':len(external)-zero_or_invalid,
       'qwen_zero_or_invalid_story_count':zero_or_invalid,
       'external_gpt_exact_matches':gpt_source_counts,'gpt_missing_or_invalid':dict(missing_or_invalid),
       'matched_prompt_groups':len(groups),'complete_two_story_groups':sum(len(v)==2 for v in groups.values()),
       'external_human_fields_exact_match_count':sum(x == 0 for x in external_ref_differences),
       'external_human_fields_within_1e-9_count':sum(x <= Fraction(1,10**9) for x in external_ref_differences),
       'external_human_fields_within_0_00005_count':sum(x <= Fraction(1,20000) for x in external_ref_differences),
       'external_human_field_count':len(external_ref_differences),
       'external_human_max_absolute_difference':float(max(external_ref_differences)) if external_ref_differences else None,
       'equal_prompt_group_dimension_mae':dim_mae,'equal_dimension_mean_mae':overall,'endpoints':endpoints,
       'composite_all_pairs':pair_summary(False),'composite_within_prompt_pairs':pair_summary(True),
       'external_minus_comparator_group_bootstrap_95':intervals,
       'original_native_admission_gate_sha256':m['GATE_SHA'],'terminal_manifest_sha256':gate_hash,
       'input_sha256':m['INPUT_SHA'],'private_reference_sha256':m['FREEZE_SHA'],
       'external_results_sha256':sha(raw),'external_git_blob':'565031e71ef771614c31f09e3d8c7ec144dc22a4',
       'gpt_source_sha256': {name: digest for name, (_, digest) in gpt_files.items()},
       'external_repo_commit':'a0f64d8eddc971e8207d82f0658dce29f06a8913',
       'limitations':['Post-hoc overlap of previously exposed human references and two prior six-dimension direct evaluators; not canonical CWR.',
                      'External file declares scores; model, train/test separation and execution are not independently authenticated.',
                      'Baseline and child20 use 0–5 while the reported GPT and Qwen results use 1–5; prompts, configurations and presentations may differ.',
                      'Stories and dimensions share prompts and raters; only complete prompt groups permit within-prompt pairing.',
                      'Source code says exhausted failed Qwen parses become zeros; these are excluded rather than treated as scores.',
                      'The README describes fine-tuned GPT-4o-mini for the single-reason file, but the saved script uses an empty model variable; execution and fine-tuned status are unverified.']}
data=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
with args.output.open('xb') as f: f.write(data)
print(json.dumps({'sha256':sha(data),'matched':len(rows),'groups':len(groups),
                  'external_reference_close':out['external_human_fields_within_1e-9_count'],
                  'external_reference_fields':len(external_ref_differences),'mean_mae':overall}))
