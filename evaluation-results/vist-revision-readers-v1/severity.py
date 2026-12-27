"""Development only: ordinal tails and single-reader deletion sensitivity."""
from collections import defaultdict
import json
import sys

import numpy as np

from analyze import AXES, SEED, sign
from design import partition, read, PINS, TEAMS


def cases(paths):
    groups, overlap = partition(paths)
    data = defaultdict(lambda: defaultdict(dict))
    for model,path in zip(PINS,paths,strict=True):
        for row in read(path,model):
            key = model,row["story_id"]
            if groups[key]>=55 or row["team"] not in TEAMS:
                continue
            scores = [int(row[k]) for k in AXES[:4]]
            if not all(1<=v<=5 for v in scores):
                raise ValueError("Invalid score")
            data[key][row["team"]][row["workerId"]] = dict(craft=sum(scores[:3]),share=scores[3])
    for key,panel in sorted(data.items()):
        draft,edit = (panel[k] for k in TEAMS)
        readers = draft.keys() & edit.keys()
        if len(readers)!=overlap[key] or len(draft)!=5 or len(edit)!=5:
            raise ValueError("Panel changed")
        for focal in sorted(readers):
            peers = (draft.keys() | edit.keys())-{focal}
            def direction(axis,drop=None):
                def total(side):
                    ids = (side.keys() & peers)-{drop}
                    return sum(side[i][axis] for i in ids),len(ids)
                a,n = total(draft)
                b,m = total(edit)
                return sign(b*n-a*m)
            yield key[0],groups[key],edit[focal]["share"]-draft[focal]["share"],{
                k:(direction(k),{direction(k,w) for w in peers}) for k in ("craft","share")}


def summarize(rows,draws):
    delta = np.array([r[2] for r in rows])
    weights = draws[:,[r[1] for r in rows]]
    weights = 100*weights/weights.sum(axis=1,keepdims=True)
    def stats(v):
        return [float(100*v.mean()),*np.percentile(weights@v,[2.5,97.5]).tolist()]
    methods = {}
    for axis in ("always","craft","share"):
        choices = [(1,{1}) if axis=="always" else r[3][axis] for r in rows]
        take = np.array([x>0 for x,_ in choices])
        robust = np.array([x>0 and s=={1} for x,s in choices])
        def describe(use):
            return dict(selected=int(use.sum()),histogram=np.bincount(delta[use]+4,minlength=9).tolist(),
                        net=stats(use*np.sign(delta)),points=stats(use*delta))
        methods[axis] = dict(pooled=describe(take),survives=describe(robust),
            strict_reversal=sum(x!=0 and -x in s for x,s in choices),
            selected_reversal=sum(x>0 and -1 in s for x,s in choices),
            selected_tie_only=sum(x>0 and 0 in s and -1 not in s for x,s in choices),
            lost_points=stats((take & ~robust)*delta),
            versus_always_points=stats((take.astype(int)-1)*delta))
    return dict(slots=len(rows),methods=methods)


def analyze(paths):
    rows = list(cases(paths))
    draws = np.random.default_rng(SEED).multinomial(55,[1/55]*55,4000)
    return {k:summarize([r for r in rows if k=="all" or r[0]==k],draws)
            for k in ("all",*PINS)}


if __name__=="__main__":
    print(json.dumps(analyze(sys.argv[1:]),indent=2,sort_keys=True,allow_nan=False))
