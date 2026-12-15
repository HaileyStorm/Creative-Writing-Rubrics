"""Retrospective coverage sensitivity for three external-context questions.

This is not a rescoring policy: it operates on reported weights and verdicts,
does not change saved statuses, and does not read reference answers.
"""
from collections import Counter
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PIN = '324257298df306a14e57b62326457fbaf2a58c3ec3ffd849c5d74046ab04b236'
raw = (ROOT / 'predictions-continuation-v1.private.json').read_bytes()
if hashlib.sha256(raw).hexdigest() != PIN: raise ValueError('Prediction freeze differs')
source = json.loads(raw)
if len(source['cases']) != 15: raise ValueError('Unexpected case count')
manuscript = 'op.outline.outline_consistency.manuscript'
timeline = 'op.outline.outline_consistency.timeline'
outline = 'core.project_and_source_fidelity.outline'
scenarios = {'baseline': set(), 'without_manuscript_and_ledger': {manuscript, timeline},
             'also_without_authoritative_outline': {manuscript, timeline, outline}}

def calculate(score, excluded):
    active = assessed_points = 0.0
    for domain in score['domains']:
        assessed = unknown = 0.0
        for q in domain['questions']:
            if q['question_id'] in excluded: continue
            weight = q['weight']; state = q['verdict']
            if state in ('YES', 'NO'): assessed += weight
            elif state == 'CANNOT_ASSESS': unknown += weight
            elif state != 'NOT_APPLICABLE': raise ValueError('Unexpected state')
        applicable = assessed + unknown
        if applicable:
            points = domain['nominal_points']
            active += points
            assessed_points += points * assessed / applicable
    return assessed_points / active if active else 0

summary = {name: {'eligible_outlines': 0, 'eligible_pairs': 0, 'near_threshold': 0}
           for name in scenarios}
excluded_states = {name: Counter() for name in scenarios if name != 'baseline'}
for case in source['cases']:
    pair = {name: [] for name in scenarios}
    for plot in case['plots']:
        score = plot['score']
        if score['hard_gate_status'] != 'VALID' or score['minimum_coverage'] != .9:
            raise ValueError('Unexpected eligibility rule')
        base = calculate(score, set())
        if abs(base - score['coverage']) > .00015: raise ValueError('Saved coverage does not reproduce')
        for name, ids in scenarios.items():
            value = calculate(score, ids)
            if abs(value - .9) <= .00015:
                summary[name]['near_threshold'] += 1
                raise ValueError('Reported precision cannot resolve threshold')
            eligible = value >= .9 and score['final_score']['observed'] is not None
            if name == 'baseline' and eligible != (score['status'] == 'SCORED'):
                raise ValueError('Saved status differs')
            summary[name]['eligible_outlines'] += eligible
            pair[name].append(eligible)
            if ids:
                for domain in score['domains']:
                    for q in domain['questions']:
                        if q['question_id'] in ids: excluded_states[name][q['verdict']] += 1
    for name in scenarios: summary[name]['eligible_pairs'] += all(pair[name])
out={'policy':'doc_outline_coverage_subset_sensitivity_v1','prediction_sha256':PIN,
     'outlines':30,'pairs':15,'coverage_threshold':.9,'summary':summary,
     'excluded_question_states':{k:dict(v) for k,v in excluded_states.items()},
     'limitations':'Post-hoc recomputation of coverage from reported weights and saved verdicts; not rescoring, new judgments, human alignment, a candidate admission policy, or authorization to alter original statuses.'}
result=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
with (ROOT/'coverage-subset-sensitivity-v1.json').open('xb') as f:f.write(result)
print(json.dumps({'sha256':hashlib.sha256(result).hexdigest(),'summary':summary,
                  'excluded_question_states':out['excluded_question_states']}))
