"""Post-hoc, same-case descriptive scale-error comparison on opened IDEST means."""
from collections import defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(sys.argv[1]).resolve()
FREEZE = 'b1d47dcbce4355b6261be8228e63bb32d7ffc32bfe8a887bba24adc92349f057'
REFERENCE = '4ebfd4787696ea4f22266393c52411aca5a7adb512301f7e76312c74fb8f68e2'
PRIMARY = '62a72bffceedd1a2ffaa8d32beff67c1d86ec0ea813afc65b5e51cb0ef6bffba'
METHODS = ('canonical', 'confidence_projection', 'direct', 'fixed_midpoint')

def checked(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest: raise ValueError('Input changed: '+path.name)
    return json.loads(raw)
def encode(q): return {'exact':str(q), 'decimal':float(q)}
def main():
    frozen = checked(ROOT/'predictions-merged-v2.private.json', FREEZE)
    refs = checked(ROOT/'selected-reference-merged-v2.private.json', REFERENCE)
    primary = checked(ROOT/'aggregate-merged-v2.json', PRIMARY)
    if refs['freeze_sha256'] != FREEZE or primary['freeze_sha256'] != FREEZE or primary['reference_sha256'] != REFERENCE:
        raise ValueError('Study bindings differ')
    predictions = {r['ordinal']:r for r in frozen['cases']}
    groups = defaultdict(list); seen = set()
    for ref in refs['cases']:
        n=ref['ordinal']
        if n in seen or n not in predictions: raise ValueError('Duplicate reference')
        seen.add(n); pred=predictions[n]
        if (pred['state'] != 'completed' or pred['story_sha256'] != ref['story_sha256'] or
            ref['reader_mean'] is None or any(pred[k] is None for k in ('canonical','confidence_projection','direct'))):
            raise ValueError('Matched observation differs')
        target=(Fraction(ref['reader_mean'])-1)/8
        values={'canonical':Fraction(str(pred['canonical']))/100,
                'confidence_projection':Fraction(pred['confidence_projection']),
                'direct':(Fraction(pred['direct'])-1)/8, 'fixed_midpoint':Fraction(1,2)}
        if not 0<=target<=1 or any(not 0<=v<=1 for v in values.values()): raise ValueError('Scale outside bounds')
        groups[ref['language']].append({k:values[k]-target for k in METHODS})
    if len(seen)!=35 or sorted(map(len,groups.values())) != [5,6,6,6,6,6]: raise ValueError('Scope differs')
    def mean_group(rows,method,absolute):
        return sum((abs(x[method]) if absolute else x[method] for x in rows),Fraction())/len(rows)
    def equal_groups(sample,method,absolute):
        return sum((mean_group(rows,method,absolute) for rows in sample.values()),Fraction())/len(sample)
    mae={m:equal_groups(groups,m,True) for m in METHODS}
    bias={m:equal_groups(groups,m,False) for m in METHODS}
    rng=random.Random(20261215); draws=[]
    keys=sorted(groups)
    for _ in range(2000):
        sample={k:[groups[k][rng.randrange(len(groups[k]))] for _ in groups[k]] for k in keys}
        draws.append(float(equal_groups(sample,'confidence_projection',True)-equal_groups(sample,'canonical',True)))
    draws.sort()
    out={'policy':'idest_prospective_posthoc_absolute_scale_v1','cases':35,'language_groups':6,
         'freeze_sha256':FREEZE,'reference_sha256':REFERENCE,'primary_aggregate_sha256':PRIMARY,
         'equal_language_mean_absolute_error':{m:encode(mae[m]) for m in METHODS},
         'equal_language_signed_error':{m:encode(bias[m]) for m in METHODS},
         'confidence_minus_canonical_mae':encode(mae['confidence_projection']-mae['canonical']),
         'bootstrap_difference_95pct':[draws[int((len(draws)-1)*.025)],draws[int((len(draws)-1)*.975)]],
         'bootstrap_draws':2000,'bootstrap_seed':20261215,
         'mapping':'CWR/100; projection unchanged; direct and reader means mapped as (x-1)/8; fixed midpoint 0.5.',
         'limits':['Post-hoc scale-error comparison, not the prespecified rank primary.',
                   'Confidence estimates verdict correctness, not directly the expected reader scale; this is not a calibration certificate.',
                   'Affine normalization assumes comparable endpoints and spacing; methods and reader constructs differ.',
                   'Stories share readers; language-stratified case bootstrap omits rater and source uncertainty.',
                   'Examples and historical exposure are not exhaustively known; no full-rubric confirmation or promotion.'],
         'new_reference_values_opened':False,'new_provider_calls':False}
    raw=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    sys.stdout.buffer.write(raw)

if __name__=='__main__': main()
