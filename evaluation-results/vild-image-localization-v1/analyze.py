"""Localize annotated image spans without treating unmarked text as a quality judgment."""
import csv
from fractions import Fraction as F
from itertools import product
import numpy as np

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import json

from design import cases, summary

NORMS = "445d363fb1f9f3e50b86d88e2f46cdc9a22b5dd8a713ce4e7be2a773d57f43c5"


def lexicon(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != NORMS:
        raise ValueError("Different Lancaster file")
    return {r["Word"].casefold(): (F(r["Minkowski3.perceptual"]), F(r["Visual.mean"]))
            for r in csv.DictReader(raw.decode("utf-8-sig").splitlines())}


def predictions(words, lex):
    strengths = {i: lex[w][0] for i, w in enumerate(words) if w in lex}

    def window(i, width):
        local = [strengths[j] for j in range(i-width, i+width+1) if j in strengths]
        return sum(local)/len(local)

    return {i: dict(two=window(i, 2), one=window(i, 1), single=v, visual=lex[words[i]][1],
                    length=len(words[i].replace("'", "")), center=-abs(2*i-len(words)+1),
                    later=i, constant=0) for i,v in strengths.items()}


def evaluate(rows, lex):
    coverage, shifts = Counter(), Counter()
    counts, authors = defaultdict(Counter), defaultdict(list)
    drift = []
    for author, _, _, words, marked in rows:
        values = predictions(words, lex)
        positive, other = set(values) & set(marked), set(values) - set(marked)
        coverage.update(contexts=1, tokens=len(words), matched=len(values),
                        marked=len(marked), matched_marked=len(positive))
        if not positive or not other:
            continue
        coverage.update(eligible=1)
        metrics = {}
        pairs = list(product(positive, other))
        orders = {}
        for method in next(iter(values.values())):
            scores = {i:v[method] for i,v in values.items()}
            order = [(scores[i]>scores[j]) - (scores[i]<scores[j]) for i,j in pairs]
            orders[method] = order
            counts[method].update(right=order.count(1), wrong=order.count(-1), tied=order.count(0))
            top = max(scores.values())
            winners = {i for i, s in scores.items() if s == top}
            metrics[method] = [.5 + .5*sum(order)/len(order), len(winners & positive)/len(winners)]
        authors[author].append(metrics)
        drift.extend(abs(float(v["two"]-v["one"])) for v in values.values())
        for a,b in zip(orders["one"], orders["two"], strict=True):
            shifts["right_both" if a == b == 1 else "wrong_both" if a == b == -1 else
                   "tied_twice" if a == b else "reversed" if a*b else "tied_once"] += 1
    n = len(authors)
    weights = np.random.default_rng(39707).multinomial(n, [1/n]*n, 4000)/n

    def estimate(x):
        return dict(point=float(x.mean()), ci95=np.percentile(weights @ x,[2.5,97.5]).tolist())

    vectors = {m: np.array([np.mean([r[m] for r in items], axis=0)
                             for items in authors.values()]) for m in counts}
    methods = {k: dict(**counts[k], credit=estimate(v[:,0]), top_hit=estimate(v[:,1]),
                       two_minus=estimate(vectors["two"][:,0]-v[:,0])) for k,v in vectors.items()}
    return dict(coverage=coverage, authors=n, methods=methods, context=shifts,
                mean_drift=sum(drift)/len(drift), max_drift=max(drift), drift_tokens=len(drift))


def analyze(source, norms):
    if summary(source) != json.loads(Path(__file__).with_name("manifest.json").read_bytes()):
        raise ValueError("Different partition")
    rows = cases(source)[0]["development"]
    lex = lexicon(norms)
    all_rows = evaluate(rows, lex)
    poetry = evaluate([r for r in rows if r[2]=="Poetry"], lex)
    methods = all_rows["methods"]
    passed = (all_rows["authors"] >= 15 and poetry["authors"] >= 10
              and methods["length"]["two_minus"]["point"] > 0
              and all(methods[k]["two_minus"]["point"] >= .05
                      and methods[k]["two_minus"]["ci95"][0] > 0
                      and poetry["methods"][k]["two_minus"]["point"] > 0
                      for k in ("single","center")))
    return dict(development=all_rows, poetry=poetry, screen=passed, draws=4000, seed=39707)


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]), sort_keys=True, indent=2, allow_nan=False))
