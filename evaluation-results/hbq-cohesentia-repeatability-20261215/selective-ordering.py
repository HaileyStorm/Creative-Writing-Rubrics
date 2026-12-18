"""Selective coherence ranking on saved paired judgments; aggregate output only."""
import argparse, json
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path

PINS = {'repeat':'590d27927a27ac3da7b30d2c27d6f3ce05904acba78aa5d32dc00cbd37997372','plan':'18cc8f39b2c8bb61dfbd70aea66e36e8f9258fa21ccdddefe7c8f13c84f49f63','first':'4ebd9c4b3eed0b2a8e71425caf0e00614314c68d1ea70a39edf62048e8ae47e6','reference':'81b55120a400ad64035c8c8507bf92780b6366a4c36d693243aa2d9343239652'}
def read(path,key):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=PINS[key]: raise ValueError('source changed: '+key)
    return json.loads(raw)
def sign(x): return (x>0)-(x<0)
def main():
    ap=argparse.ArgumentParser()
    for k in PINS: ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True); a=ap.parse_args()
    rep,plan,first,ref=(read(getattr(a,k),k) for k in PINS)
    if rep['plan_sha256']!=PINS['plan'] or rep['first_prediction_sha256']!=PINS['first'] or ref['prediction_sha256']!=PINS['first'] or rep['replayed_second_native_receipts']!=24 or len(rep['rows'])!=12 or len(plan['cases'])!=12: raise ValueError('study binding differs')
    rows=[]
    for n,(row,entry) in enumerate(zip(rep['rows'],plan['cases'],strict=True),1):
        ordinal=entry['source_ordinal']; old=first['rows'][ordinal-1]; human=ref['rows'][ordinal-1]
        if row['ordinal']!=n or entry['ordinal']!=n or old['ordinal']!=ordinal or human['ordinal']!=ordinal or entry['sourceKey']!=old['sourceKey'] or old['sourceKey']!=human['sourceKey'] or entry['storyID']!=old['storyID'] or old['storyID']!=human['storyID'] or row['stratum']!=entry['stratum']: raise ValueError('identity differs')
        if Fraction(str(row['first_canonical']))!=Fraction(str(old['cwr']['canonical'])) or Fraction(str(row['first_projection']))!=Fraction(old['cwr']['confidence_projection']) or Fraction(str(row['first_direct']))!=Fraction(str(old['direct'])): raise ValueError('first prediction differs')
        if human['holistic']['state']!='accepted' or human['holistic']['consensus'] is None: raise ValueError('reference unavailable')
        rows.append((row,Fraction(str(human['holistic']['consensus']))))
    pairs=[]; human_ties=0
    for (x,xh),(y,yh) in combinations(rows,2):
        truth=sign(xh-yh)
        if not truth: human_ties+=1; continue
        record={}
        for m in ('canonical','projection','direct'):
            d1=Fraction(str(x['first_'+m]))-Fraction(str(y['first_'+m])); d2=Fraction(str(x['second_'+m]))-Fraction(str(y['second_'+m]))
            record[m]=(sign(d1),sign(d2),abs(d1),truth)
        pairs.append(record)
    if len(pairs)!=45 or human_ties!=21: raise ValueError('pair partition differs')
    result={}
    for method in ('canonical','projection','direct'):
        tab=Counter(); selected=[]
        for pair in pairs:
            p,q,g,t=pair[method]
            category='both_tie' if p==q==0 else 'first_tie' if p==0 else 'second_tie' if q==0 else 'same' if p==q else 'reversed'
            outcome='first_tie' if p==0 else 'first_correct' if p==t else 'first_wrong'
            tab[(category,outcome)]+=1
            if p!=0 and p==q: selected.append(p==t)
        count=len(selected)
        # First direct pass: rank strict directions by |score gap|, without using human outcomes.
        eligible=sorted([(p['direct'][2],p['direct'][0]==p['direct'][3]) for p in pairs if p['direct'][0]],key=lambda v:v[0],reverse=True)
        if count>len(eligible): raise ValueError('direct control cannot match coverage')
        correct=Fraction(); wrong=Fraction(); remain=count; index=0; threshold=None; fraction=Fraction()
        while remain and index<len(eligible):
            gap=eligible[index][0]; end=index
            while end<len(eligible) and eligible[end][0]==gap: end+=1
            group=eligible[index:end]; take=min(remain,len(group)); f=Fraction(take,len(group))
            correct+=f*sum(ok for _,ok in group); wrong+=f*sum(not ok for _,ok in group)
            remain-=take; threshold=str(gap); fraction=f; index=end
        result[method]={'both_passes_agree':{'shown':count,'correct':sum(selected),'wrong':count-sum(selected),'withheld':45-count},'direct_single_gap_control':{'shown':count,'expected_correct_fraction':str(correct),'expected_wrong_fraction':str(wrong),'threshold_gap':threshold,'boundary_fraction':str(fraction)},'cross_tab':{k:{z:tab[(k,z)] for z in ('first_correct','first_wrong','first_tie')} for k in ('same','reversed','first_tie','second_tie','both_tie')}}
    result={'policy':'cohesentia_selective_ordering_v1','input_sha256':PINS,'cases':12,'all_pairs':66,'human_ties':human_ties,'strict_pairs':len(pairs),'methods':result,'limitations':'Post-hoc selected sample; shared stories and raters; same-model passes. Fractional threshold ties are expected values, not observed deterministic outcomes.'}
    encoded=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode();
    with a.output.open('xb') as f: f.write(encoded)
    print(json.dumps(result,indent=2)); print('sha256',sha256(encoded).hexdigest())
if __name__=='__main__': main()
