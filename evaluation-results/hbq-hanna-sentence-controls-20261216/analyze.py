"""Compare published sentence-similarity features on prior HANNA coherence ratings."""
from collections import Counter, defaultdict
from fractions import Fraction
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path
import random
import runpy
import sys

ap = argparse.ArgumentParser()
ap.add_argument('--visual-root', type=Path, required=True)
ap.add_argument('--freeze-file', type=Path, required=True)
ap.add_argument('--output', type=Path, required=True)
ap.add_argument('--source-transcripts', type=Path)
ap.add_argument('--source-features', type=Path)
args = ap.parse_args()
V = args.visual_root
base = V / 'hanna-sol61-serial-20261130'
prior = base / 'hanna-balanced24-reference-analysis-20261201'
stage = base / 'hanna-reserve-balanced24-continuation-v2-20261201'
external = V / 'cohesentia-external-coherence-20261216'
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
input_raw = read(base/'hanna-reserve50-input-stage-20261201/input-run-01/reserve50-inputs.json', m['INPUT_SHA'])
bindings = m['input_bindings'](input_raw, selected)
input_rows = {r['story_id']:r for r in json.loads(input_raw)['inputs'] if r['story_id'] in selected}
if len(input_rows) != 48: raise ValueError('Selected input count differs')
if bool(args.source_transcripts) != bool(args.source_features):
    raise ValueError('Supply both external CSV files or neither')
if args.source_transcripts:
    for p, expected in ((args.source_transcripts, 'b8f493ec93c8c8d3f4a7fd6893c78f5e7b711896'),
                        (args.source_features, '0d2ce0a74f26eaa57599e3d872655b0662141a01')):
        raw = p.read_bytes()
        if hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() != expected:
            raise ValueError('External source Git blob differs')
    with args.source_transcripts.open(encoding='utf8', newline='') as f:
        text_rows = [{'index':r[''], 'text':r['Text']} for r in csv.DictReader(f)]
    with args.source_features.open(encoding='utf8', newline='') as f:
        feat_rows = [{'index':r[''], 'first':float(r['first_order_coherence']) if r['first_order_coherence'] else None,
                      'second':float(r['second_order_coherence']) if r['second_order_coherence'] else None}
                     for r in csv.DictReader(f)]
else:
    texts = read(external/'source-text-only.private.jsonl', 'b0f627fcdff4772ef69e64eb3964f2eca4ea92dc2411854db11f2d883d6e5f02')
    features = read(external/'source-textdescriptives-only.private.jsonl', '856ea88f802ab12eb00fdebf50418612ec181fa89e5cf20d9ed30d967c065234')
    text_rows = [json.loads(x) for x in texts.splitlines()]
    feat_rows = [json.loads(x) for x in features.splitlines()]
index = defaultdict(list)
for row in text_rows: index[row['text']].append(row['index'])
feat = {row['index']:row for row in feat_rows}
if len(feat) != len(feat_rows): raise ValueError('Duplicate feature row')
cells = plan['cells']
terminals = {c['ordinal']:(stage/'study'/f"cell-{c['ordinal']:03d}"/'terminal.json').read_bytes() for c in cells}
gate_hash = m['verify_terminal_gate'](gate, cells, terminals)
pred = {c['ordinal']:m['project_prediction'](terminals[c['ordinal']], c) for c in cells}
targets = m['project_targets'](read(args.freeze_file, m['FREEZE_SHA']), bindings)
grouped = defaultdict(list)
truncations = []
excluded = Counter()
for sid, binding in bindings.items():
    original = input_rows[sid]['story']
    if sha(original.encode('utf8')) != binding['story_sha256']: raise ValueError('Story identity differs')
    last = max(original.rfind(c) for c in '.!?"')
    snippet = original if last == -1 else original[:last+1]
    matches = index[snippet]
    if len(matches) != 1:
        excluded['unmatched_or_ambiguous'] += 1
        continue
    f = feat.get(matches[0])
    if not f or f['first'] is None or f['second'] is None:
        excluded['missing_feature'] += 1
        continue
    truncations.append(len(original)-len(snippet))
    row = {'human': targets[sid]['Coherence'], 'first': Fraction(str(f['first'])),
           'second': Fraction(str(f['second'])), 'words': len(original.split())}
    for c in cells:
        if c['story_id'] == sid:
            name = 'baseline' if c['arm'] == 0 else 'child20'
            row[name] = pred[c['ordinal']]['scores']['Coherence']
            row[name+'_coverage'] = pred[c['ordinal']]['coverage']['Coherence']
    if 'baseline' not in row or 'child20' not in row: raise ValueError('Missing original score')
    grouped[binding['prompt_group_id']].append(row)
rows = [r for group in grouped.values() for r in group]
arms = ('baseline', 'child20', 'first', 'second', 'words')
def sign(value): return (value > 0) - (value < 0)
def compute(pairs):
    counts = {k: Counter() for k in arms}; tied_ref = 0; strict = []
    for a,b in pairs:
        direction = sign(a['human']-b['human'])
        if not direction:
            tied_ref += 1
            continue
        points = {}
        for k in arms:
            result = sign(a[k]-b[k])
            state = 'tie' if not result else 'agree' if result == direction else 'oppose'
            counts[k][state] += 1
            points[k] = 1 if state == 'tie' else 2 if state == 'agree' else 0
        strict.append(points)
    n = len(strict)
    return {'reference_ties': tied_ref, 'strict_pairs': n,
        'methods':{k:{'agree':counts[k]['agree'], 'tie':counts[k]['tie'], 'oppose':counts[k]['oppose'],
            'credit':float(Fraction(2*counts[k]['agree']+counts[k]['tie'], 2*n)) if n else None}
            for k in arms}}, strict
within_pairs = [tuple(group) for group in grouped.values() if len(group) == 2]
within, strict_by_group = compute(within_pairs)
cross, _ = compute(itertools.combinations(rows, 2))
rng = random.Random(20261216); diffs = {k:[] for k in ('first','second')}
for _ in range(3000):
    selected_pairs = [within_pairs[rng.randrange(len(within_pairs))] for _ in within_pairs]
    _, values = compute(selected_pairs)
    if values:
        for k in diffs:
            diffs[k].append(sum(p[k]-p['child20'] for p in values)/(2*len(values)))
intervals = {}
for k, values in diffs.items():
    values.sort()
    intervals[k+'_minus_child20'] = {'point':within['methods'][k]['credit']-within['methods']['child20']['credit'],
        'group_bootstrap_95':[values[int(.025*(len(values)-1))],values[int(.975*(len(values)-1))]],
        'usable_draws':len(values)}
out = {'policy':'hanna_saved_sentence_controls_v1', 'planned_stories':48, 'matched_stories':len(rows),
       'planned_groups':24, 'matched_groups':len(grouped), 'complete_groups':len(within_pairs),
       'excluded':dict(excluded), 'truncated_stories':sum(n>0 for n in truncations),
       'truncated_more_than_10_characters':sum(n>10 for n in truncations),
       'truncated_more_than_50_characters':sum(n>50 for n in truncations),
       'maximum_removed_characters':max(truncations,default=0),
       'direct_coherence_score_distribution':{k:{'count':len(rows),
           'reported_coverage':sum(r[k+'_coverage'] for r in rows),
           'score_0':sum(r[k] == 0 for r in rows), 'score_at_most_1':sum(r[k] <= 1 for r in rows),
           'score_at_least_4':sum(r[k] >= 4 for r in rows), 'score_5':sum(r[k] == 5 for r in rows)}
           for k in ('baseline', 'child20')},
       'within_prompt':within, 'all_story_pairs':cross, 'within_prompt_differences':intervals,
       'source_text_git_blob':'b8f493ec93c8c8d3f4a7fd6893c78f5e7b711896',
       'source_feature_git_blob':'0d2ce0a74f26eaa57599e3d872655b0662141a01',
       'input_sha256':m['INPUT_SHA'], 'reference_sha256':m['FREEZE_SHA'],
       'terminal_manifest_sha256':gate_hash,
       'limitations':['Development sample with previously opened references, not independent confirmation.',
         'External features use cleaned and often truncated texts; direct judges received original text.',
         'Reported sentence similarities were reused, not independently computed; source uses en_core_web_sm.',
         'Prior baseline and child20 are direct six-dimension judges, not canonical CWR.',
         'Within-prompt pairs share readers and prompts; group bootstrap is conditional on this selected panel.']}
data = (json.dumps(out, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
with args.output.open('xb') as f: f.write(data)
print(json.dumps({'sha256':sha(data), 'matched':len(rows), 'truncated':out['truncated_stories'],
                  'within_prompt':within, 'differences':intervals}, sort_keys=True))
