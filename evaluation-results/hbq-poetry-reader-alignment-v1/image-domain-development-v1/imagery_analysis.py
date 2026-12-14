"""Compare saved image-domain predictions on already-opened reader-AA cases."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
VIS = Path(os.environ.get('CWR_PRIVATE_VISUAL_ROOT', HERE.parent))
OUTPUT = Path(os.environ.get('CWR_AGGREGATE_OUTPUT', HERE / 'aggregate.json'))
ROOT = VIS / 'hanna-sol61-serial-20261130/poetry-rating-tools'
GATE_SHA = 'a0c5a7b2084a74d3672468abe48ace249bf8452facd26498c36204bc128f2c61'
PLAN_SHA = 'd1352bf20765e7870ade15db9310942a511f747d96fe5629be53d5a6e89924d7'
PROJECTION_SHA = 'd29421b2d77f3046522ddd0925de27ffcc5d3675c13bff0fe3358b82e2a2678f'
OLD_SHA = 'e9582bc74dc7721401a6e5c4f7027f0d9888d1c9a0c19a44a15ba15ae2e9199f'
BUNDLE_SHA = '711ec8c63886bda119de68ac03eb202ffb2136eaa0200db17ac03de6eb15e704'
SOURCES = {'ratings.py': '977b5629ed45d489966d64e919d946448e517c11c37fabb8a2ad0a26d2bec620',
           'analyze_fixed.py': 'c0ede0ddfd6d068972d89949e0169da5341ae274c1d127a4e21a96714f2f2127'}

def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Changed input: ' + str(path))
    return json.loads(data)

for name, digest in SOURCES.items():
    if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
        raise ValueError('Changed source: ' + name)
sys.path.insert(0, str(ROOT))
import ratings
import analyze_fixed

gate = checked(ROOT / 'plan-01/prediction-completion.json', GATE_SHA)
plan, loaded_gate = ratings.load_plan(ROOT / 'plan-01', PLAN_SHA)
if loaded_gate != gate or (gate['original_count'], gate['remaining_count'], gate['excluded_count']) != (12, 11, 1):
    raise ValueError('Unexpected prediction cohort')
projection = checked(ROOT / 'projection-03-blocks/projection.json', PROJECTION_SHA)
old = checked(ROOT / 'analysis-02-blocks.json', OLD_SHA)
ids = [x['item_id'] for x in gate['items']]
refs = [x for x in projection['aggregates'] if x['dimension'] == 'AA']
imagery_refs = [x for x in projection['aggregates'] if x['dimension'] == 'Imagery']
if [x['item_id'] for x in imagery_refs] != ids:
    raise ValueError('Imagery reference order differs')
if (projection['cohort'] != ids or [x['item_id'] for x in refs] != ids
        or projection['plan_sha256'] != PLAN_SHA
        or projection['prediction_completion_sha256'] != plan['prediction_completion']['sha256']):
    raise ValueError('Reference binding differs')
bundle = checked(VIS / 'deepspeare-source/render-cwr-v2/compiled-bundle.json', BUNDLE_SHA)
signature = [(x['question']['id'], x['effective_weight']) for x in bundle['domain_questions'] if x['domain_id'] == 'image']
if len(signature) != 6 or any(x['domain_points'] != 18 for x in bundle['domain_questions'] if x['domain_id'] == 'image'):
    raise ValueError('Unexpected comparison domain')
root = Path(gate['study_root'])
scores, projected, selected, direct, whole, human = [], [], [], [], [], []
human_imagery = [x['mean'] for x in imagery_refs]
state_counts = Counter()
for item, ref in zip(gate['items'], refs):
    dirname = item['directory']
    if Path(dirname).name != dirname:
        raise ValueError('Unexpected case path')
    def saved(name):
        key = dirname + '/' + name
        expected = gate['files'][key]
        data = (root / dirname / name).read_bytes()
        if len(data) != expected['bytes'] or hashlib.sha256(data).hexdigest() != expected['sha256']:
            raise ValueError('Changed prediction: ' + key)
        return json.loads(data)
    result = saved('cwr/score.json')
    terminal = saved('aa-request/terminal.json')
    domains = [x for x in result['domains'] if x['domain_id'] == 'image']
    if result['status'] != 'SCORED' or terminal['response']['status'] != 'SCORED' or len(domains) != 1:
        raise ValueError('Missing scored case')
    domain = domains[0]
    if ([(q['question_id'], q['weight']) for q in domain['questions']] != signature
            or domain['nominal_points'] != 18):
        raise ValueError('Image domain ID/weights differ')
    scores.append(Fraction(str(domain['score']['observed'])) / 18)
    weighted = Fraction()
    denominator = Fraction()
    for q in domain['questions']:
        state_counts[q['verdict']] += 1
        if q['verdict'] not in ('YES','NO'):
            if q['verdict'] not in ('NOT_APPLICABLE','CANNOT_ASSESS'):
                raise ValueError('Unexpected domain state')
            continue
        confidence = Fraction(str(q['confidence']))
        weight = Fraction(str(q['weight']))
        if not (0 <= confidence <= 1 and weight > 0):
            raise ValueError('Invalid confidence or weight')
        denominator += weight
        weighted += weight * (confidence if q['verdict']=='YES' else 1-confidence)
    if not denominator:
        raise ValueError('No assessed image questions')
    projected.append(weighted / denominator)
    selected.append(domain['coverage'] >= 0.88)
    whole.append(result['final_score']['observed'])
    direct.append(terminal['response']['result']['score'])
    human.append(ref['mean'])

if any(abs(analyze_fixed.spearman(x, human) - y) > 1e-12 for x, y in
       [(whole, old['primary']['cwr_vs_human']), (direct, old['primary']['aa_vs_human'])]):
    raise ValueError('Original comparison did not reproduce')
indices = [i for i, ok in enumerate(selected) if ok]
def pair_stats(values, human=human):
    counts = Counter({'agrees': 0, 'opposes': 0, 'model_tie': 0, 'human_mean_tie': 0})
    for i, j in combinations(indices, 2):
        hs = (human[i] > human[j]) - (human[i] < human[j])
        ms = (values[i] > values[j]) - (values[i] < values[j])
        counts['human_mean_tie' if not hs else 'model_tie' if not ms else 'agrees' if hs == ms else 'opposes'] += 1
    n = sum(counts.values())
    return {**counts, 'half_tie_credit': (counts['agrees'] + (counts['model_tie'] + counts['human_mean_tie']) / 2) / n if n else None}

if ratings.completion(root, gate['study_sha256']) != gate:
    raise ValueError('Prediction snapshot changed')
result = {'study': 'poetry_image_confidence_vs_imagery_posthoc_v1', 'planned': 12, 'scored': 11,
          'qualified_domain_coverage_0_88': len(indices), 'missing_or_unqualified_planned': 12 - len(indices),
          'unique_image_scores': len({scores[i] for i in indices}), 'pairs': len(indices)*(len(indices)-1)//2,
          'image_domain': pair_stats(scores), 'confidence_projection': pair_stats(projected), 'direct_aa': pair_stats(direct), 'whole_cwr': pair_stats(whole),
          'projection_unique_scores': len({projected[i] for i in indices}), 'image_verdict_states': dict(state_counts),
          'imagery_reference': {'image_domain': pair_stats(scores, human_imagery), 'confidence_projection': pair_stats(projected, human_imagery), 'direct_appeal': pair_stats(direct, human_imagery), 'whole_cwr': pair_stats(whole, human_imagery)},
          'prediction_gate_sha256': GATE_SHA, 'reference_projection_sha256': PROJECTION_SHA,
          'prior_analysis_sha256': OLD_SHA, 'comparison_bundle_sha256': BUNDLE_SHA,
          'method': 'For assessed image questions, weight YES by confidence and NO by one minus confidence, divide by assessed weight; preserve the domain coverage selection. Confidence is a self-report, not a calibrated probability.',
          'limits': 'Post-hoc, already-exposed development data; overlapping readers and dependent poem pairs. Image criteria IDs and weights match the later comparison bundle; historical wording and presented context are not established identical. Reader imagery and appeal need not have identical meaning to the rubric image and language criteria, and direct appeal targets a different construct from imagery. One planned poem is missing. No prospective validation, new judgments or promotion.'}
encoded = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
with OUTPUT.open('xb') as out:
    out.write(encoded)
print(encoded.decode())
print('aggregate_sha256', hashlib.sha256(encoded).hexdigest())
