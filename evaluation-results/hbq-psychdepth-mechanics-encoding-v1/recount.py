"""Count saved mechanics-verdict differences on the 12 reversed pairs.

This is an aggregate trace, not an assessment of which verdict is correct.
No human reference, original prose, or provider request is read.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import hashlib, json

import argparse
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--visual-root', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
VIS = args.visual_root
HERE = VIS / 'psychdepth-domain-sensitivity-20261212'
ROOT = VIS / 'psychdepth-practical-20261208'
def read(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest: raise ValueError('Changed input: ' + path.name)
    return data
def sign(n): return (n > 0) - (n < 0)

queue = json.loads(read(VIS / 'psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json',
                        '01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736'))
inventory = json.loads(read(ROOT / 'verified-predictions/manifest-known-through-061.json',
                            '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'))
prior = json.loads(read(HERE / 'domain-omissions-v1.json', 'ab453788829a204e6e76563678f4d7ac4648aa241f969cf74597085eabbf334d'))
entries = {x['ordinal']: x for x in queue['entries']}
input_root = VIS / 'psychdepth-input-extractor-20261203/inputs-v1'
input_manifest = json.loads(read(input_root / 'manifest.json', 'ca78a0ed227116f18be2eddd5a7d7722b1eeebff883e5c87e6d6be10f24cf7a2'))
fields = {r['ordinal']:r['fields']['text'] for r in input_manifest['entries']}
groups = defaultdict(list)
c1_cases = 0
all_questions = None
for entry in inventory['records']:
    n = entry['case']
    if n < 5: continue
    proof = json.loads(read(ROOT / f'verified-predictions/case-{n:03d}.json', entry['sha256']))['cwr_local_replay']
    report = json.loads(read(ROOT / f'case-{n:03d}/cwr-run/score.json', proof['score_sha256']))
    domains = {d['domain_id']:d for d in report['domains']}
    if len(domains) != 9 or report['active_nominal_points'] != 100 or report['status'] != 'SCORED' or any(not d['active'] for d in domains.values()):
        raise ValueError('Unexpected score domain or status')
    mechanics = domains['mechanics']
    if mechanics['nominal_points'] != 5: raise ValueError('Mechanics points differ')
    questions = {q['question_id']:(q['verdict'], Fraction(str(q['weight']))) for q in mechanics['questions']}
    if len(questions) != 7: raise ValueError('Mechanics question set differs')
    domain_scores = {k:Fraction(str(v['score']['observed'])) for k,v in domains.items()}
    penalty = Fraction(str(report['penalty_deduction']['observed']))
    alternative = max(Fraction(), sum((v for k,v in domain_scores.items() if k != 'mechanics'), Fraction()) * Fraction(100,95) - penalty)
    if all_questions is None: all_questions = set(questions)
    if set(questions) != all_questions: raise ValueError('Mechanics question identities differ')
    field = fields[n]; text_raw = (input_root / field['relative_path']).read_bytes()
    if {'bytes':len(text_raw),'sha256':hashlib.sha256(text_raw).hexdigest()} != field['UTF8_file']: raise ValueError('Text bytes differ')
    c1 = any(0x80 <= ord(c) <= 0x9f for c in text_raw.decode('utf-8'))
    c1_cases += c1
    groups[entries[n]['premise_id']].append({'original':Fraction(str(report['final_score']['observed'])),
       'alternative':alternative, 'mechanics':domain_scores['mechanics'], 'questions':questions, 'c1':c1})
if sum(map(len, groups.values())) != 51 or len(groups) != 10 or c1_cases != 19: raise ValueError('Panel or C1 count differs')

counts, kinds = Counter(), Counter()
reversals, pairs, both_assessed = 0, 0, 0
c1_pairs = Counter()
for group in groups.values():
    for a,b in combinations(group, 2):
        pairs += 1
        if sign(a['original'] - b['original']) * sign(a['alternative'] - b['alternative']) != -1: continue
        reversals += 1
        if a['c1'] != b['c1']:
            c1_pairs['cross_condition'] += 1
            favored_original = a if a['original'] > b['original'] else b
            favored_alternative = a if a['alternative'] > b['alternative'] else b
            c1_pairs['original_favors_c1'] += int(favored_original['c1'])
            c1_pairs['omission_favors_c1'] += int(favored_alternative['c1'])
        elif a['c1']:
            c1_pairs['both_c1'] += 1
        else:
            c1_pairs['both_without_c1'] += 1
        if a['questions'].keys() != b['questions'].keys(): raise ValueError('Question membership differs')
        for qid in a['questions']:
            state_a, weight_a = a['questions'][qid]; state_b, weight_b = b['questions'][qid]
            if weight_a != weight_b: raise ValueError('Mechanics weights differ')
            if state_a != state_b:
                counts[qid] += 1
                kinds['YES_NO' if {state_a,state_b} == {'YES','NO'} else 'includes_unassessed_or_not_applicable'] += 1
        both_assessed += int(all(x[0] in {'YES','NO'} for x in a['questions'].values()) and all(x[0] in {'YES','NO'} for x in b['questions'].values()))
if pairs != 110 or reversals != prior['domains']['mechanics']['pairs']['strict_reversals'] or reversals != 12:
    raise ValueError('Prior reversal accounting differs')
result = {'policy':'psychdepth_mechanics_leaf_encoding_v1','cases':51,'premises':10,
  'within_premise_pairs':pairs,'reversed_pairs':reversals,'both_banks_fully_assessed':both_assessed,
  'different_verdict_pair_counts_by_question':{qid:counts[qid] for qid in sorted(all_questions)}, 'different_verdict_pairs_by_state_type':dict(kinds),
  'c1_input_cases':c1_cases, 'reversed_pairs_by_c1_condition':dict(c1_pairs),
  'limits':['The 12 pairs were selected after observing score reversals; stories can occur in multiple pairs.',
    'Differences are saved model judgments, not evidence of correctness or cause.',
    'Alternative orders reconstructed from rounded domain scores; prior scorer replay found the same count of 12 reversals, not a verified pair-by-pair match here.',
    'Source text bytes were read only to count C1 presence; no text or human ratings were emitted.',
    'Observed C1 characters do not establish intended encoding, reader-visible text, or causal effect.']}
raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
with args.output.open('xb') as output: output.write(raw)
print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'result':result},sort_keys=True))
