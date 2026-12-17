"""Compare the saved imagery confidence projection with a matched peer reference."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
INDIVIDUAL = '7f4b384d32cdc98c8cf82ed9defd018675fed1ec1f62a43fc1b15f695dc13b5a'
PRIOR = '771d006e48d0cdc3d8f4f11038f197ef0007434b58ba6de76bf9f7563a908f18'
CONFIDENCE_PRIOR = '91594dac20c45bbef045a9dcdb17d1d22ffc48d5aee9f9d61b80aeda663e6e7e'

def read(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError('Changed input: ' + path.name)
    return data

def load(path, expected):
    return json.loads(read(path, expected))

def sign(a, b):
    return (a > b) - (a < b)

def main():
    global SOURCE, VIS, LIVE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study-root', type=Path, required=True)
    parser.add_argument('--visualization-root', type=Path, required=True)
    parser.add_argument('--confidence-aggregate', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    SOURCE = args.study_root.resolve(strict=True)
    VIS = args.visualization_root.resolve(strict=True)
    LIVE = VIS / 'poetry-sensory-reader-20261216/live-v1'
    read(SOURCE / 'individual_reader_comparison.py', INDIVIDUAL)
    old = runpy.run_path(str(SOURCE / 'individual_reader_comparison.py'))
    prior = load(SOURCE / 'individual-reader-aggregate-v1.json', PRIOR)
    confidence_prior = load(args.confidence_aggregate, CONFIDENCE_PRIOR)
    sys.path.insert(0, str(SOURCE))
    read(SOURCE / 'freeze.py', old['FREEZER'])
    projector = read(SOURCE / 'project_references.py', old['PROJECTOR']).decode('utf-8')
    needle = 'return rows, diagnostics, {panel: len(panel_used[panel]) for panel in PANEL_IDS}'
    if projector.count(needle) != 1:
        raise ValueError('Projector seam changed')
    ns = {'__name__':'reader_projection_for_aggregate', '__file__':str(SOURCE / 'project_references.py')}
    exec(compile(projector.replace(needle, needle + ', dispositions'), ns['__file__'], 'exec'), ns)
    plan = load(VIS / 'poetry-sensory-reader-20261216/prepared-v1/plan.json', old['PLAN'])
    pred = load(SOURCE / 'predictions-v1.private.json', old['PRED'])
    ref = load(SOURCE / 'reader-means-v1.private.json', old['REF'])
    if (pred['plan_sha256'] != old['PLAN'] or pred['replayed_native_receipts'] != 81
            or ref['predictions_sha256'] != old['PRED'] or len(plan['cases']) != 27):
        raise ValueError('Prediction binding changed')
    source_parser = VIS / 'poetry-imagery-reserve-20261214/project_references_combined_v1.py'
    read(source_parser, ns['PROJECTOR_PIN'])
    parse_rows = runpy.run_path(str(source_parser))['rows']
    tools = VIS / 'hanna-sol61-serial-20261130/poetry-rating-tools'
    acquired = tools / 'acquisition-01'
    acquisition = load(acquired / 'acquired.json', ns['ACQ_PIN'])
    if len(acquisition['records']) != 51 or {x['participant_id'] for x in acquisition['records']} != ns['BEHAVIORAL']:
        raise ValueError('Reader membership changed')
    read(tools / 'ratings.py', ns['RATINGS_PIN'])
    ratings = SimpleNamespace(**runpy.run_path(str(tools / 'ratings.py')))
    projected, diagnostics, used, dispositions = ns['project'](
        plan, acquisition['records'], ratings.identity_index(), ratings, parse_rows, acquired)
    if (projected != ref['case_means'] or dict(diagnostics) != ref['source_identity_diagnostics']
            or used != ref['distinct_readers_with_usable_ratings']):
        raise ValueError('Reader projection changed')
    values = {key: obs[0][1] for key, obs in dispositions.items()
              if obs and len(set(obs)) == 1 and obs[0][0] == 'valid'}
    by_case = {x['case_id']:x for x in pred['rows']}
    if len(by_case) != 27:
        raise ValueError('Prediction case count changed')
    methods, means = {}, {}
    for case, reference in zip(plan['cases'], ref['case_means'], strict=True):
        p = by_case[case['case_id']]
        if p['case_id'] != reference['case_id'] or p['story_sha256'] != reference['story_sha256']:
            raise ValueError('Case/reference mismatch')
        work = LIVE / p['case_id'] / 'cwr'
        admission = load(work.parent / 'cwr.admitted.json', p['cwr']['admission_sha256'])
        if (admission['case'] != p['ordinal'] or admission['arm'] != 'cwr'
                or admission['seal']['score_sha256'] != p['cwr']['score_sha256']):
            raise ValueError('Admission binding changed')
        score = load(work / 'score.json', p['cwr']['score_sha256'])
        verdicts = [json.loads(line) for line in read(work / 'verdicts.jsonl', admission['seal']['verdicts_sha256']).splitlines() if line.strip()]
        if len(score['domains']) != 1 or len(verdicts) != 6 or score['status'] != 'SCORED':
            raise ValueError('Score unavailable')
        questions = {q['question_id']:q for q in score['domains'][0]['questions']}
        if set(questions) != set(p['cwr']['states']):
            raise ValueError('Question bank changed')
        numerator = denominator = Fraction()
        for v in verdicts:
            q = questions[v['question_id']]
            state = v['verdict']
            if state != q['verdict'] or state != p['cwr']['states'][v['question_id']] or q['confidence'] != v['confidence']:
                raise ValueError('Verdict binding changed')
            if state in ('NOT_APPLICABLE', 'CANNOT_ASSESS'):
                continue
            conf, weight = Fraction(str(q['confidence'])), Fraction(str(q['weight']))
            if state not in ('YES','NO') or not 0 <= conf <= 1 or weight <= 0:
                raise ValueError('Invalid confidence or weight')
            numerator += weight * (conf if state == 'YES' else 1-conf)
            denominator += weight
        if not denominator or p['direct']['score'] is None:
            raise ValueError('Incomplete common support')
        methods[case['item_id']] = {'cwr':Fraction(str(p['cwr']['score'])),
            'confidence':numerator/denominator, 'direct':Fraction(str(p['direct']['score']))}
        means[case['item_id']] = Fraction(reference['panels']['all_behavioral']['mean_exact'])
    cases = [x['item_id'] for x in plan['cases']]
    pairs = list(combinations(range(len(cases)), 2))
    mean_counts = Counter()
    for i,j in pairs:
        truth = sign(means[cases[i]], means[cases[j]])
        if truth:
            d = sign(methods[cases[i]]['confidence'], methods[cases[j]]['confidence'])
            mean_counts['tie' if not d else 'agree' if d == truth else 'oppose'] += 1
    if mean_counts != Counter(agree=242, tie=2, oppose=107):
        raise ValueError('Previous reader-mean confidence partition changed')
    names = ('cwr','confidence','direct','other_readers')
    readers = sorted(ns['BEHAVIORAL'])
    valid = np.zeros((len(readers), len(pairs)), dtype=np.int8)
    credits = np.zeros((len(readers), len(pairs), len(names)), dtype=np.int8)
    counts = {name:Counter() for name in names}
    missing = tied = no_peer = 0
    for ri,reader in enumerate(readers):
        for pi,(i,j) in enumerate(pairs):
            left,right = cases[i],cases[j]
            a,b = values.get((left,reader)), values.get((right,reader))
            if a is None or b is None:
                missing += 1
                continue
            truth = sign(a,b)
            if not truth:
                tied += 1
                continue
            peers = [p for p in readers if p != reader and (left,p) in values and (right,p) in values]
            if len(peers) < 2:
                no_peer += 1
                continue
            valid[ri,pi] = 1
            for mi,name in enumerate(names):
                if name == 'other_readers':
                    d = sign(sum(values[(left,p)] for p in peers), sum(values[(right,p)] for p in peers))
                else:
                    d = sign(methods[left][name], methods[right][name])
                label = 'tie' if not d else 'agree' if d == truth else 'oppose'
                counts[name][label] += 1
                credits[ri,pi,mi] = {'agree':2,'tie':1,'oppose':0}[label]
    if (missing,tied,no_peer,int(valid.sum())) != (1014,5118,0,11769):
        raise ValueError('Published common support changed')
    pooled = {}
    equal = {}
    denominator = valid.sum(axis=1)
    if np.any(denominator == 0):
        raise ValueError('Unexpected reader without strict pairs')
    for mi,name in enumerate(names):
        c = counts[name]
        pooled[name] = {'agree':c['agree'],'ties':c['tie'],'oppose':c['oppose'],
                        'n':sum(c.values()),'credit':(2*c['agree']+c['tie'])/(2*sum(c.values()))}
        equal[name] = float(np.mean(credits[:,:,mi].sum(axis=1) / (2*denominator)))
        if name in ('cwr','direct','other_readers') and (pooled[name] != prior['pooled'][name]
                or abs(equal[name]-prior['equal_reader_credit'][name]) > 1e-12):
            raise ValueError('Published reader comparison changed')
        if name == 'confidence' and (pooled[name] != confidence_prior['pooled'][name]
                or abs(equal[name]-confidence_prior['equal_reader_credit'][name]) > 1e-12):
            raise ValueError('Published confidence comparison changed')
    pair_left = np.array([i for i,j in pairs])
    pair_right = np.array([j for i,j in pairs])
    rng = np.random.default_rng(20261217)
    draws = {'confidence_minus_cwr':[], 'confidence_minus_direct':[], 'confidence_minus_other_readers':[]}
    invalid = 0
    for _ in range(4000):
        poem_weights = rng.multinomial(len(cases), np.full(len(cases), 1/len(cases)))
        reader_weights = rng.multinomial(len(readers), np.full(len(readers), 1/len(readers)))
        pair_weights = poem_weights[pair_left] * poem_weights[pair_right]
        den = valid @ pair_weights
        active_weights = reader_weights * (den > 0)
        if not active_weights.sum():
            invalid += 1
            continue
        scores = np.zeros((len(readers),len(names)), dtype=float)
        numerators = np.einsum('rpm,p->rm', credits, pair_weights, optimize=True)
        np.divide(numerators, 2*den[:,None], out=scores, where=den[:,None] > 0)
        averages = (scores * active_weights[:,None]).sum(axis=0) / active_weights.sum()
        draws['confidence_minus_cwr'].append(float(averages[1]-averages[0]))
        draws['confidence_minus_direct'].append(float(averages[1]-averages[2]))
        draws['confidence_minus_other_readers'].append(float(averages[1]-averages[3]))
    intervals = {k: [float(x) for x in np.percentile(v,[2.5,97.5])] if v else None for k,v in draws.items()}
    out = {'policy':'poetry_confidence_peer_sensitivity_v1', 'protocol_sha256':sha256((HERE/'PROTOCOL.md').read_bytes()).hexdigest(),
           'source_analyzer_sha256':INDIVIDUAL, 'source_individual_aggregate_sha256':PRIOR,
           'source_confidence_aggregate_sha256':CONFIDENCE_PRIOR,
           'predictions_sha256':old['PRED'], 'reader_means_sha256':old['REF'],
           'poems':len(cases), 'readers':len(readers), 'strict_common_slots':int(valid.sum()),
           'missing_slots':missing, 'reader_ties':tied, 'peer_unavailable':no_peer,
           'reader_mean_confidence_partition':dict(mean_counts), 'pooled':pooled, 'equal_reader_credit':equal,
           'bootstrap':{'seed':20261217,'replicates':4000,'invalid':invalid,'percentile_95':intervals,
             'scope':'Joint poem and reader reweighting, conditional on fixed eligibility, predictions, and the original other-reader means; the peer means are not recomputed in bootstrap draws.'},
           'limitations':['Retrospective same-source development, not independent confirmation.',
             'Model confidence is self-reported, not a calibrated probability.',
             'The peer comparator averages many other readers, not a single rater or a human ceiling.',
             'Shared poems and readers, original selection, presentation and construct differences limit inference.']}
    data = (json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with args.output.open('xb') as f:
        f.write(data)
    print(json.dumps({'sha256':sha256(data).hexdigest(), 'pooled':pooled,
                      'equal_reader_credit':equal, 'intervals':intervals, 'invalid':invalid}, sort_keys=True))

if __name__ == '__main__':
    main()
