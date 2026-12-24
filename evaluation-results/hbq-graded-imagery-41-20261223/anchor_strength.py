"""Do sensory ties resolve reader rankings beyond a fixed replay?"""
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import sys

import numpy as np

from combine import REPEAT
from evidence_repeat import WORD, checked
from repeat_metrics import FIRST, DRAWS, SEED, SCALES, interval, load, matched_inputs

NORMS = "445d363fb1f9f3e50b86d88e2f46cdc9a22b5dd8a713ce4e7be2a773d57f43c5"


def inputs(study, norms):
    paths = [study/name for name in ("predictions-v1.private.json","repeat-v1.private.json")]
    first, second, votes, _ = matched_inputs(*paths, study/"reader-means-v1.private.json", REPEAT)
    fields = "Auditory Gustatory Haptic Interoceptive Olfactory Visual".split()
    reader = csv.DictReader(checked(norms,NORMS).decode("utf-8-sig").splitlines())
    lex = {r["Word"].casefold():sum(F(r[k+".mean"]) for k in fields)/6 for r in reader}
    rows, keep = [], []
    for i, item in enumerate(load(paths[0],FIRST)["rows"]):
        text = checked(study/"prepared-v1"/item["case_id"]/"story.txt",item["story_sha256"]).decode()
        types = {w.replace("’","'").casefold() for w in WORD.findall(text)} - {"like","as"}
        known = types & lex.keys()
        if known and votes[i].any():
            keep.append(i)
            rows.append((first[i],second[i],sum(lex[w] for w in known)/len(known)))
    return rows,votes[keep]

def measure(rows, votes, equal):
    n = len(rows)
    i,j = np.triu_indices(n,1)
    if equal:
        mask = [rows[x][0]["words"]==rows[y][0]["words"] for x,y in zip(i,j)]
        i,j = i[mask],j[mask]
    rng = np.random.default_rng(SEED)

    def draws(size):
        return np.vstack([np.ones(size,dtype=int),rng.multinomial(size,np.full(size,1/size),DRAWS)])

    readers, poems = draws(votes.shape[1]), draws(n)
    total, seen = readers@votes.T, readers@(votes>0).T
    truth = np.sign(total[:,i]*seen[:,j]-total[:,j]*seen[:,i])
    weight = truth*poems[:,i]*poems[:,j]
    denom = abs(weight).sum(axis=1)
    strict = truth[0]!=0

    def order(x):
        return np.array([(x[a]>x[b])-(x[a]<x[b]) for a,b in zip(i,j)])

    def net(x):
        with np.errstate(invalid="ignore"):
            return (weight@x)/denom

    def credit(x):
        return .5+.5*net(x)

    def counts(x):
        z = x*truth[0]
        return [int((z>0).sum()),int(((x==0)&strict).sum()),int((z<0).sum())]

    def report(a,b):
        stable = np.where(a==b,a,0)
        right,_,wrong = counts(stable)
        return dict(credit=[interval(credit(x)) for x in (a,b)], counts=[counts(a),counts(b)],
                    right=right, wrong=wrong, net=interval(net(stable)),
                    flips=int((strict & (a*b<0)).sum()),
                    tied_once=int((strict & ((a==0)!=(b==0))).sum()),
                    tied_twice=int((strict & (a==0) & (b==0)).sum()))

    strength = order([r[2] for r in rows])
    words = order([r[0]["words"] for r in rows])
    results = {k:dict(counts=counts(x),credit=interval(credit(x)))
               for k,x in (("words",words),("strength",strength))}
    for key in ("cwr","graded","direct"):
        a,b = [order([r[t][key] for r in rows]) for t in (0,1)]
        results[key] = report(a,b)
        if not equal:
            lo,hi = SCALES[key]
            scores = [r[t][key] for r in rows for t in (0,1)]
            drift = np.array([float(100*abs(r[0][key]-r[1][key])/(hi-lo)) for r in rows])
            results[key].update(floor=scores.count(lo), ceiling=scores.count(hi),
                                drift_pct=interval((poems@drift)/n))
        if key=="cwr":
            continue
        c,d = [np.where(x==0,strength,x) for x in (a,b)]
        e,f = [np.where(x==0,words,x) for x in (a,b)]
        results[key+"_words"] = report(e,f)
        word_gain = net(np.where(e==f,e,0)-np.where(a==b,a,0))
        word_replay = net(np.where((a==0)&(b==0),words,0))
        results[key+"_words"].update(net_gain=interval(word_gain), fixed=interval(word_replay),
                                     remaining=interval(word_gain-word_replay))
        s = results[key+"_strength"] = report(c,d)
        gain = net(np.where(c==d,c,0)-np.where(a==b,a,0))
        replay = net(np.where((a==0)&(b==0),strength,0))
        s.update(minus_base=[interval(credit(x)-credit(y)) for x,y in ((c,a),(d,b))],
                 minus_length_rule=[interval(credit(x)-credit(y)) for x,y in ((c,e),(d,f))],
                 net_gain=interval(gain), fixed=interval(replay), remaining=interval(gain-replay))
    return dict(pairs=len(i),strict=int(strict.sum()),methods=results)


if __name__ == "__main__":
    rows, votes = inputs(*map(Path,sys.argv[1:]))
    out = dict(rated=len(rows),norms=NORMS,draws=DRAWS,seed=SEED,
               all=measure(rows,votes,False),equal=measure(rows,votes,True))
    s = out["all"]["methods"]["graded_strength"]
    out["screen"] = (min(x["point"] for x in s["minus_base"])>=.02 and
                     min(x["point"] for x in s["minus_length_rule"])>=0 and s["remaining"]["point"]>0)
    print(json.dumps(out,sort_keys=True,indent=2,allow_nan=False))
