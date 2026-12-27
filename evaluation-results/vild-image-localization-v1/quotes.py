"""Exploratory localization of a fixed word budget, development only."""
from collections import defaultdict
import json
from pathlib import Path
import sys

import numpy as np

from analyze import cases, lexicon, predictions, summary


def evaluate(rows,lex):
    authors = defaultdict(list)
    ties = defaultdict(int)
    sizes = []
    for author,_,_,words,marked in rows:
        values = predictions(words,lex)
        if not values or len(words)<5:
            raise ValueError("No matched anchor or insufficient context")
        mask = set(marked)
        sizes.append(len(words))
        def metrics(i):
            start = max(0,min(i-2,len(words)-5))
            overlap = len(mask.intersection(range(start,start+5)))
            return np.array([i in mask,overlap/5,(overlap-(i in mask))/4,
                             overlap/len(mask),2*overlap/(5+len(mask))])
        scores = {i:metrics(i) for i in values}
        result = {}
        for method in ("visual","single","two","length","center","constant"):
            peak = max(v[method] for v in values.values())
            picks = [i for i,v in values.items() if v[method]==peak]
            ties[method] += int(len(picks)>1)
            result[method] = np.mean([scores[i] for i in picks],axis=0)
        # Preserve visual's hit/miss probability but randomize location within class.
        by_hit = defaultdict(list)
        for i,v in scores.items():
            by_hit[i in mask].append(v)
        hit = result["visual"][0]
        result["conditioned"] = sum((hit if key else 1-hit)*np.mean(v,axis=0)
                                    for key,v in by_hit.items())
        authors[author].append(result)
    n = len(authors)
    weights = np.random.default_rng(39707).multinomial(n,[1/n]*n,4000)/n
    vectors = {k:np.array([np.mean([r[k] for r in group],axis=0)
                           for group in authors.values()]) for k in result}
    def estimate(v):
        return [float(v.mean()),*np.percentile(weights@v,[2.5,97.5]).tolist()]
    methods = {}
    for k,v in vectors.items():
        gap = vectors["visual"]-v
        methods[k] = dict(zip(("hit","precision","other_four","recall","f1"),
                              map(estimate,v.T),strict=True))
        methods[k].update(visual_minus_other_four=estimate(gap[:,2]),
                          visual_minus_f1=estimate(gap[:,4]))
    return dict(contexts=len(rows),authors=n,shortest=min(sizes),tied_peaks=ties,methods=methods)


def analyze(source,norms):
    if summary(source)!=json.loads(Path(__file__).with_name("manifest.json").read_bytes()):
        raise ValueError("Changed partition")
    rows = cases(source)[0]["development"]
    lex = lexicon(norms)
    return dict(all=evaluate(rows,lex),poetry=evaluate([r for r in rows if r[2]=="Poetry"],lex))


if __name__=="__main__":
    print(json.dumps(analyze(*sys.argv[1:]),indent=2,sort_keys=True,allow_nan=False))
