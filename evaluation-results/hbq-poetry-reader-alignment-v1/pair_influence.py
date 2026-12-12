"""Leave one poem out of the saved development panel; emit aggregates only."""
import argparse
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

ROOT=None
def sha(raw): return hashlib.sha256(raw).hexdigest()
def checked(path, pin):
    raw=path.read_bytes()
    if sha(raw)!=pin: raise ValueError('Changed source: '+path.name)
    return raw

def main():
    global ROOT
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools-dir", type=Path, required=True)
    ROOT=parser.parse_args().tools_dir.resolve(strict=True)
    checked(ROOT/'ratings.py','977b5629ed45d489966d64e919d946448e517c11c37fabb8a2ad0a26d2bec620')
    sys.path.insert(0,str(ROOT))
    import ratings
    plan,gate=ratings.load_plan(ROOT/'plan-01','d1352bf20765e7870ade15db9310942a511f747d96fe5629be53d5a6e89924d7')
    projection=ratings.parse(checked(ROOT/'projection-03-blocks/projection.json','d29421b2d77f3046522ddd0925de27ffcc5d3675c13bff0fe3358b82e2a2678f'))
    saved=json.loads(checked(ROOT/'pairwise-reader-agreement-v1.json','e2666110c2c2d4e5c237b6de688269cae20b8d63ad429faf046c599a6c21132a'))
    items=gate['items']; ids=[item['item_id'] for item in items]
    if (len(ids)!=11 or projection['cohort']!=ids or projection['prediction_completion_sha256']!=plan['prediction_completion']['sha256']):
        raise ValueError('Panel binding differs')
    refs=[x for x in projection['aggregates'] if x['dimension']=='AA']
    if [x['item_id'] for x in refs]!=ids: raise ValueError('Reference membership differs')
    scores=[]; human=[]; root=Path(gate['study_root'])
    for item,ref in zip(items,refs):
        d=root/item['directory']
        score=ratings.parse(ratings.read(d/'cwr/score.json'))
        terminal=ratings.parse(ratings.read(d/'aa-request/terminal.json'))
        if score['status']!='SCORED' or terminal['response']['status']!='SCORED': raise ValueError('Missing prediction')
        scores.append((score['final_score']['observed'],terminal['response']['result']['score']))
        human.append(ref['mean'])
    def credit(indices,arm):
        total=Fraction()
        for i,j in combinations(indices,2):
            h=(human[i]>human[j])-(human[i]<human[j])
            d=(scores[i][arm]>scores[j][arm])-(scores[i][arm]<scores[j][arm])
            total+=Fraction(1,2) if not h or not d else Fraction(h==d)
        return total/Fraction(len(indices)*(len(indices)-1),2)
    full=[credit(list(range(11)),i) for i in (0,1)]
    if any(abs(float(x)-saved['arms'][key]['half_tie_credit_mean'])>1e-12 for x,key in zip(full,('cwr','comparator'))):
        raise ValueError('Saved pair credit differs')
    deltas=[]
    for omitted in range(11):
        idx=[i for i in range(11) if i!=omitted]
        deltas.append(credit(idx,1)-credit(idx,0))
    if ratings.completion(root,gate['study_sha256'])!=gate: raise ValueError('Completion snapshot changed')
    out={'policy':'poetry_pair_credit_leave_one_out_v1','poems':11,'planned_original':12,
         'pairs_per_deletion':45,'omissions':11,
         'full_difference':float(full[1]-full[0]),
         'difference_range':[float(min(deltas)),float(max(deltas))],
         'positive':sum(x>0 for x in deltas),'zero':sum(x==0 for x in deltas),'negative':sum(x<0 for x in deltas),
         'source_pair_sha256':'e2666110c2c2d4e5c237b6de688269cae20b8d63ad429faf046c599a6c21132a',
         'limits':'Post-hoc single-poem influence on an exposed 11-poem development sample. The 45 pairs per deletion and recurring readers are dependent; this is not a confidence interval, population result or independent validation.'}
    raw=(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    print(json.dumps(out,sort_keys=True))
    print('sha256',sha(raw))

if __name__=='__main__': main()
