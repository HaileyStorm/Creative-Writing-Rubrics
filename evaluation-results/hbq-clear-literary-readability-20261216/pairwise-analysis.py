"""Compare frozen two-order CLEAR choices with the existing matched baselines."""
import argparse
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import random

OLD_FREEZE = 'cba09b624f579e64cbc2d47a2278bcebbaccab36246425a703955332a08aa286'
REFERENCE = 'fb4c02224844efc9df1acfbff79555a5f60911512b826043d9b2333e3c974df6'
PLAN = 'eb573c06fba52ade44506fce110cb437c2a976664a87bd8b7058296f61d8117c'
METHODS = ('pairwise', 'canonical', 'confidence_projection', 'direct', 'flesch', 'inverse_words')

def digest(raw): return sha256(raw).hexdigest()
def load(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected: raise ValueError('Input differs: ' + path.name)
    return json.loads(raw)
def sign(a, b): return (a > b) - (a < b)
def map_choice(order, decision):
    if decision == 'tie': return 0
    if decision == 'cannot_assess' or decision is None: return None
    if decision not in ('A','B') or order not in ('AB','BA'): raise ValueError('Unexpected decision')
    return 1 if (order == 'AB') == (decision == 'A') else -1
def points(prediction, truth):
    return Fraction(1,2) if prediction == 0 else Fraction(int(prediction == truth))
def bootstrap(rows):
    rng = random.Random(20261217); diffs = {'direct':[], 'flesch':[], 'canonical':[]}
    for _ in range(2000):
        sample = [rows[rng.randrange(len(rows))] for _ in rows]
        for m in diffs:
            diffs[m].append(float(sum((points(r['pairwise'],r['truth'])-points(r[m],r['truth']) for r in sample),Fraction())/len(sample)))
    for m, values in diffs.items():
        values.sort(); diffs[m] = [values[(len(values)-1)*p//1000] for p in (25,975)]
    return {'draws':2000,'seed':20261217,'candidate_minus_intervals':diffs,
            'interpretation':'Conditional pair resampling with fixed selected passages and teacher estimates; shared teachers are not resampled.'}

def compare(predictions, prior, references):
    requests = {r['index']:r for r in predictions['cases']}
    before = {r['ordinal']:r for r in prior['cases']}
    refs = {r['ordinal']:r for r in references['cases']}
    if set(requests) != set(range(1,31)) or set(before) != set(range(1,31)) or set(refs) != set(range(1,31)):
        raise ValueError('Case inventory differs')
    if len(requests) != len(predictions['cases']) or len(before) != len(prior['cases']) or len(refs) != len(references['cases']):
        raise ValueError('Duplicate identity')
    stable = []; all_eligible = []; statuses = Counter(); by_order = {'AB':Counter(), 'BA':Counter()}
    for pair in range(1,16):
        outcomes = [requests[2*pair-1], requests[2*pair]]
        if any(r['pair'] != pair for r in outcomes) or {r['order'] for r in outcomes} != {'AB','BA'}:
            raise ValueError('Pair order differs')
        decisions = []
        for r in outcomes:
            decision = map_choice(r['order'], r['decision']) if r['state'] == 'completed' else None
            decisions.append(decision); by_order[r['order']][r['decision'] if decision is not None else 'missing_or_unassessable'] += 1
        if None in decisions: status = 'missing_or_unassessable'
        elif decisions[0] != decisions[1]: status = 'order_disagreement'
        elif decisions[0] == 0: status = 'stable_tie'
        else: status = 'stable_choice'
        statuses[status] += 1
        x, y = before[pair], before[pair+15]; a, b = refs[pair], refs[pair+15]
        if (x['state'] != 'completed' or y['state'] != 'completed' or
            any(z[k] is None for z in (x,y) for k in ('canonical','confidence_projection','direct')) or
            any(z[k] is None for z in (a,b) for k in ('teacher_ease','flesch'))):
            statuses['missing_baseline_or_reference'] += 1; continue
        truth = sign(Decimal(a['teacher_ease']), Decimal(b['teacher_ease']))
        if not truth: statuses['reference_tie'] += 1; continue
        row = {'truth':truth, 'pairwise':decisions[0] if status in ('stable_tie','stable_choice') else 0,
               'canonical':sign(x['canonical'],y['canonical']),
               'confidence_projection':sign(Fraction(x['confidence_projection']),Fraction(y['confidence_projection'])),
               'direct':sign(x['direct'],y['direct']), 'flesch':sign(Decimal(a['flesch']),Decimal(b['flesch'])),
               'inverse_words':sign(Fraction(1,x['words']),Fraction(1,y['words']))}
        all_eligible.append(row)
        if status in ('stable_tie','stable_choice'): stable.append(row)
    def summary(rows):
        output = {}
        for m in METHODS:
            counts = Counter({'match':0,'opposite':0,'tie':0})
            for row in rows:
                choice = row[m]
                counts['tie' if not choice else 'match' if choice == row['truth'] else 'opposite'] += 1
            total = len(rows)
            output[m] = {'pair_counts':dict(counts), 'credit':None if not total else float(
                sum((points(r[m],r['truth']) for r in rows),Fraction())/total)}
        return output
    primary = summary(stable); sensitivity = summary(all_eligible)
    sufficient = len(stable) >= 12
    if sufficient:
        def exact(method):
            c = primary[method]['pair_counts']
            return Fraction(2*c['match'] + c['tie'], 2*len(stable))
        candidate = exact('pairwise')
        screen = candidate - exact('direct') >= Fraction(5,100) and candidate - exact('flesch') >= Fraction(-5,100)
    else: screen = None
    return {'policy':'clear_pairwise_development_comparison_v1','planned_pairs':15,'stable_strict_pairs':len(stable),
            'eligible_pairs_including_unresolved':len(all_eligible),'dispositions':dict(statuses),
            'responses_by_display_order':{k:dict(v) for k,v in by_order.items()},
            'primary_methods':primary,'all_eligible_unresolved_half_credit':sensitivity,
            'screen_defined':sufficient,'screen_met':screen,'bootstrap':bootstrap(stable) if stable else None,
            'limits':['Outcome-exposed development cases; format and target audience changed together.',
                      'Teacher estimates are fitted, shared-rater measurements, not student comprehension tests.',
                      'Stable-only membership can be selective; unresolved-half-credit is sensitivity, not an observed tie.',
                      'Public inputs may be in model training; no candidate promotion or independent confirmation.']}

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--freeze-sha256',required=True)
    parser.add_argument('--study-dir',type=Path,required=True); parser.add_argument('--prior-dir',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True); args=parser.parse_args()
    predictions=load(args.study_dir/'predictions-v1.private.json',args.freeze_sha256)
    if (predictions.get('policy')!='clear_pairwise_predictions_v1' or predictions.get('plan_sha256')!=PLAN
            or predictions.get('references_opened_by_freezer') is not False): raise ValueError('Freeze differs')
    prior=load(args.prior_dir/'predictions-v1.private.json',OLD_FREEZE)
    references=load(args.prior_dir/'selected-reference-v1.private.json',REFERENCE)
    if references.get('freeze_sha256')!=OLD_FREEZE: raise ValueError('Prior references differ')
    result=compare(predictions,prior,references)
    result.update(freeze_sha256=args.freeze_sha256, prior_freeze_sha256=OLD_FREEZE, reference_sha256=REFERENCE,
                  analyzer_sha256=digest(Path(__file__).read_bytes()))
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with args.output.open('xb') as out: out.write(raw); out.flush(); os.fsync(out.fileno())
    print(json.dumps({'aggregate_sha256':digest(raw),'stable_strict_pairs':result['stable_strict_pairs'],'screen_met':result['screen_met']}))

if __name__=='__main__': main()
