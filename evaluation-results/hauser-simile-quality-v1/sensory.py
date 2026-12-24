"""Compare sensory profiles on HAUSER development rewrites only."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

from analyze import partition, scores

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.visual_anchor import LANCASTER_SHA256, _WORD

METHODS = ("specific", "cosine", "strength", "visual", "types", "words", "jaccard",
           "quality", "relevance_KB", "BERTS_large")


def words(text):
    return {m.group().replace("’", "'").casefold() for m in _WORD.finditer(text)} - {"like","as"}


def prepare(path, norms):
    if sha256(norms.read_bytes()).hexdigest() != LANCASTER_SHA256:
        raise ValueError("Different norms")
    groups, info = partition(path)
    ids = {i for g in groups for i in g}
    with path.open(encoding="utf-8-sig",newline="") as f:
        data = {i:r for i,r in enumerate(csv.DictReader(f)) if i in ids}
    senses = "Auditory Gustatory Haptic Interoceptive Olfactory Visual".split()
    with norms.open(encoding="utf-8-sig",newline="") as f:
        lex = {r["Word"].casefold(): [float(r[k+".mean"]) for k in senses] for r in csv.DictReader(f)}
    literal = [words(data[g[0]]["literal_sentences"]) for g in groups]
    profiles = np.array([np.mean([lex[k] for k in sorted(t & lex.keys())],axis=0) for t in literal])
    profiles /= np.linalg.norm(profiles,axis=1,keepdims=True)
    values = {}
    for n,g in enumerate(groups):
        for i in g:
            new = sorted((words(data[i]["similes"])-literal[n]) & lex.keys())
            if not new:
                continue
            matrix = np.array([lex[k] for k in new])
            v = matrix.mean(axis=0)
            similarity = profiles @ (v/np.linalg.norm(v))
            fit = (len(groups)*similarity - similarity.sum())/(len(groups)-1)
            if not np.isfinite(fit).all():
                raise ValueError("Invalid profile")
            a,y = scores(data[i])
            a.update(specific=float(fit[n]), cosine=float(similarity[n]), strength=float(v.mean()),
                     visual=float(matrix[:,-1].max()), types=len(new))
            values[i] = a,y,np.delete(fit,n)
    kept = [[i for i in g if i in values] for g in groups]
    if len(values)!=66 or sum(len(g)*(len(g)-1)//2 for g in kept)!=85:
        raise ValueError("Coverage differs")
    return kept,values,info


def direction(x):
    return 0 if abs(x)<=1e-12 else 1 if x>0 else -1

def compare(groups, values, column):
    grid, counts, transitions = [], {k:Counter() for k in METHODS}, Counter()
    strict = 0
    for g in groups:
        rows = []
        for i,j in combinations(g,2):
            a,x,u = values[i]
            b,y,v = values[j]
            h = direction(x[column]-y[column])
            if not h:
                continue
            strict += 1
            row = []
            for k in METHODS:
                outcome = h*direction(a[k]-b[k])
                counts[k][outcome] += 1
                row.append((1+outcome)/2)
            rows.append(row)
            base = direction(a["specific"]-b["specific"])
            for delta in u-v:
                transitions[base*direction(delta)] += 1
        if rows:
            grid.append(np.mean(rows,axis=0))
    n = len(grid)
    w = np.random.default_rng(5505).multinomial(n,np.full(n,1/n),10000)
    draws = np.vstack((np.mean(grid,axis=0), w@grid/n))

    def interval(x):
        return [float(x[0]),*np.percentile(x[1:],[2.5,97.5]).tolist()]

    return dict(groups=n, strict=strict, reader_ties=85-strict,
                exploratory_strength_minus_quality=interval(
                    draws[:,METHODS.index("strength")]-draws[:,METHODS.index("quality")]),
                substitutions=dict(same=transitions[1], reversed=transitions[-1], tied=transitions[0]),
                methods={k:dict(credit=interval(x), specific_minus=interval(draws[:,0]-x),
                                counts=[counts[k][j] for j in (1,0,-1)])
                         for k,x in zip(METHODS,draws.T,strict=True)})


if __name__ == "__main__":
    groups, values, inventory = prepare(*map(Path,sys.argv[1:]))
    results = [compare(groups,values,i) for i in range(4)]
    primary = results[0]
    screen = (primary["groups"]>=15 and primary["methods"]["specific"]["credit"][0]>=.60
              and all(primary["methods"][k]["specific_minus"][0]>=.03 for k in METHODS[1:])
              and sum(all(s["methods"][k]["specific_minus"][0]>0 for k in ("cosine","strength"))
                      for s in results[1:])>=2)
    print(json.dumps(dict(inventory=inventory, norms=LANCASTER_SHA256, eligible=len(values),
                          screen=screen, mean=primary, columns=results[1:]),
                     sort_keys=True, indent=2, allow_nan=False))
