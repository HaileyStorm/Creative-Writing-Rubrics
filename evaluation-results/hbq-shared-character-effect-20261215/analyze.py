"""Compare saved full-rubric effect-domain and overall rankings on an exposed panel."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import hashlib, json, random, types

HERE = Path(__file__).resolve().parent
VIS = HERE.parent
ROOT = VIS / 'shared-character-reference-20261213'

def read(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('Changed source: ' + path.name)
    return raw

def main():
    source = ROOT / 'analysis-design/analyze_v2.py'
    raw = read(source, '47a6ad61aab7923d9b367d7ff9be0a8f53c386aa0d7e8243b5791884900bdf5c')
    m = types.ModuleType('shared_analysis'); m.__file__ = str(source)
    exec(compile(raw, str(source), 'exec'), m.__dict__)
    design = 'd4e92b0d8e0e35b8a276884efa0b5a3cea162a5a41a670e5e80069e79911cbb6'
    read(ROOT/'analysis-design/ANALYSIS_CONTRACT_V1.md', design)
    p = {**m.PINS, 'design': design}
    inputs = m.checked(ROOT/'inputs.csv', p['inputs'])
    selection = m.decode(m.checked(ROOT/'selection-v1.json', p['selection']))
    plan = m.decode(m.checked(ROOT/'render-cwr/plan.json', p['cwr_plan']))
    direct = m.decode(m.checked(ROOT/'direct-render/packet/manifest.json', p['direct_manifest']))
    cross = m.decode(m.checked(ROOT/'serial-run/live-v1/crosswalk.json', p['crosswalk']))
    fs = 'aa8b9ee3d327658a1cad22c50e0be29245b1f9dd221fe0e05cecda092435b7af'
    js = 'a6160b1cc62d6370773a11dbea2770c23494b73b4967c4a47009e27833949f55'
    freeze = m.decode(read(ROOT/'predictions-freeze-3956.private.json', fs))
    join = m.decode(read(ROOT/'original-join-3956.json', js))
    cases, originals = m.bind(inputs, selection, plan, direct, cross, freeze, join, p, js)
    terminal = m.decode(m.checked(ROOT/'serial-run/live-v1/terminal.json', join['terminal_sha256']))
    m.terminal_summary(terminal, join, cross, cases)
    prior = m.decode(read(ROOT/'analysis-3956.private.json', 'f4ad43f31d5db3d2293d67d365a2425c36eb07e7ac8e195f97c3ebc07326fa77'))
    by_id = {c['source_id']: c for c in cases}
    for n, row in enumerate(cross['cases'], 1):
        case = by_id[row['source_id']]
        owner = ROOT/'serial-run/live-v1'/f'case-{n:03d}'
        meta = m.decode((owner/'cwr-completed.json').read_bytes())
        if meta['case_result_seal']['sha256'] != case['cwr']['receipt_sha256']:
            raise ValueError('Case seal does not match frozen prediction')
        native = m.decode((owner/'native-directories.json').read_bytes())
        run = Path(native['cwr']).resolve(strict=True)
        if not run.is_relative_to(VIS.resolve()):
            raise ValueError('Saved run outside visualization root')
        seal = m.decode(read(run/'case-result-seal.json', case['cwr']['receipt_sha256']))
        if (seal['case'] != row['cwr_case'] or seal['plan_sha256'] != p['cwr_plan']
                or seal['story']['sha256'] != row['text_sha256']
                or seal['files']['score']['sha256'] != meta['score']['sha256']
                or seal['files']['score']['bytes'] != meta['score']['bytes']):
            raise ValueError('Saved seal does not bind this story and score')
        score = m.decode(read(run/'score.json', meta['score']['sha256']))
        if score['status'] != 'SCORED' or score['hard_gate_status'] != 'VALID' or Fraction(str(score['final_score']['observed'])) != Fraction(str(case['cwr']['value'])):
            raise ValueError('Saved overall score differs from frozen prediction')
        domain = [d for d in score['domains'] if d['domain_id'] == 'effect']
        if len(domain) != 1 or domain[0]['score']['observed'] is None or not domain[0]['nominal_points']:
            raise ValueError('Effect domain unavailable')
        case['effect'] = Fraction(str(domain[0]['score']['observed'])) / Fraction(str(domain[0]['nominal_points']))
    refs = m.source_reference(m.checked(ROOT/'references-sealed.csv', p['reference']), cases, originals)
    methods = ('cwr','effect','direct','words')
    outputs = {}
    for axis in m.AXES:
        pairs = list(combinations(cases, 2))
        v = m.pair_stats(pairs, refs, axis, methods)
        old = prior['axes'][axis]['pairs']['all']
        if v['common'] != old['common'] or any(v['outcomes'][k] != old['outcomes'][k] for k in m.METHODS):
            raise ValueError('Prior matched outcomes differ')
        outputs[axis] = {'strict_pairs':v['common'], 'outcomes':v['outcomes'],
            'credit':{k:float(Fraction(2*x['matches']+x['ties'],2*v['common'])) for k,x in v['outcomes'].items()}}
    # Paired resampling of stories preserves overlap of derived pairs; repeated
    # draws of one story are not self-comparisons.
    pool = []
    for i,j in combinations(range(len(cases)),2):
        x,y=cases[i],cases[j]
        a,b=(m.mean_reference(refs[c['source_id']],'interestingness',1) for c in (x,y))
        if a is None or b is None or a == b: continue
        sy=m.sign(a,b)
        credit=lambda v: Fraction(1,2) if not v else int(v==sy)
        pool.append((i,j,credit(m.sign(x['effect'],y['effect']))-credit(m.sign(x['cwr']['value'],y['cwr']['value']))))
    if len(pool) != outputs['interestingness']['strict_pairs']: raise ValueError('Pair count differs')
    rng=random.Random(20261215); draws=[]
    for _ in range(10000):
        c=Counter(rng.randrange(len(cases)) for _ in cases); den=0; total=Fraction()
        for i,j,d in pool:
            w=c[i]*c[j]; den+=w; total+=w*d
        if den: draws.append(float(total/den))
    draws.sort()
    output={'policy':'shared_character_effect_diagnostic_v1','stories':len(cases),'axes':outputs,
            'effect_minus_cwr_interestingness_story_bootstrap_95':[draws[249],draws[9749]],
            'bootstrap_usable':len(draws),'prior_prediction_freeze_sha256':fs,'prior_analysis_sha256':'f4ad43f31d5db3d2293d67d365a2425c36eb07e7ac8e195f97c3ebc07326fa77',
            'limitations':['Post-hoc selected and exposed 12-story development panel; nine stories were modified.',
            'Pairs share stories; source reader identities and exact display are uncertain.',
            'Effect is normalized saved observed points, omits overall penalties and is not a separate judgment.',
            'Story bootstrap does not model reader dependence, source selection or other uncertainty.',
            'No provider call, new reader label, candidate promotion or independent confirmation.']}
    raw=(json.dumps(output,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with (HERE/'aggregate.json').open('xb') as f:f.write(raw)
    print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'axes':outputs,'bootstrap':output['effect_minus_cwr_interestingness_story_bootstrap_95']}))

if __name__ == '__main__': main()
