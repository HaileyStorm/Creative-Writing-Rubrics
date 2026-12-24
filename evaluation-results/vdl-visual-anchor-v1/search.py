"""Retrieve a fixed budget of lines, then use identical visual highlights."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import sys

import numpy as np

from analyze import mask
from freeze import HERE, archive, project


def chapter_rows(text, rows, lex, flags):
    for spans, picks in rows:
        if not picks["visual"]:
            continue
        matched = {text[i:j].casefold() for i,j in picks["constant"]}
        visual, sensory = [sorted((lex[w][k] for w in matched),reverse=True) for k in (0,1)]
        scores = dict(cluster=sum(visual[:3]), peak=visual[0], sensory=sum(sensory[:3]),
                      length=len(spans), random=0)
        marks = [[all(f[i:j]) for f in flags] for i,j in picks["visual"]]
        hits = [F(sum(all(x) for x in marks),len(marks))]
        hits.extend(F(sum(v),len(marks)) for v in zip(*marks))
        hits.append(int(any(all(all(f[i:j]) for f in flags) for i,j in spans)))
        yield scores,hits


def evaluate(chapters, budget):
    cells = defaultdict(list)
    ties = Counter()
    for rows in chapters:
        for key in rows[0][0]:
            scores = [s[key] for s,_ in rows]
            cutoff = sorted(scores,reverse=True)[budget-1]
            fraction = F(budget-sum(x>cutoff for x in scores),scores.count(cutoff))
            ties[key] += fraction < 1
            weights = [fraction if x==cutoff else int(x>cutoff) for x in scores]
            if sum(weights)!=budget:
                raise ValueError("Line budget differs")
            selected = [sum(w*v for w,v in zip(weights,col)) for col in zip(*(v for _,v in rows))]
            cells[key].append([float(x/budget) for x in selected] +
                              [float(selected[-1]/sum(v[-1] for _,v in rows))])
    draws = np.random.default_rng(20190521).multinomial(8,[.125]*8,10000)/8
    target = np.array(cells["cluster"])

    def interval(x):
        return [float(x.mean()),*np.percentile(draws@x,[2.5,97.5]).tolist()]

    result = {}
    for k,values in cells.items():
        data = np.array(values)
        gap = target-data
        result[k] = dict(joint=interval(data[:,0]), annotators=data[:,1:3].mean(axis=0).tolist(),
                         precision=interval(data[:,3]), recall=interval(data[:,4]),
                         cluster_minus=interval(gap[:,0]), wins=int((gap[:,0]>0).sum()),
                         cutoff_split_chapters=ties[k])
    return result

def analyze(path, norms):
    outputs, pins = project(path,norms)
    if pins != json.loads((HERE/"manifest.json").read_bytes()):
        raise ValueError("Different predictions")
    with Path(norms).open(encoding="utf-8-sig",newline="") as f:
        lex = {r["Word"].casefold():(F(r["Visual.mean"]), F(r["Minkowski3.perceptual"]))
               for r in csv.DictReader(f)}
    chapters = []
    with archive(path) as z:
        for chapter,(text,rows) in outputs.items():
            flags = [mask(z,chapter,a,text,Counter()) for a in (1,2)]
            chapters.append(list(chapter_rows(text,rows,lex,flags)))
    scores = {n:evaluate(chapters,n) for n in (5,10,20)}
    primary = scores[10]
    passed = (primary["cluster"]["joint"][0]>=.60 and
              all(v["cluster_minus"][0]>=.05 and v["cluster_minus"][1]>0
                  for k,v in primary.items() if k!="cluster") and
              all(x>y for k in ("length","random") for x,y in
                  zip(primary["cluster"]["annotators"],primary[k]["annotators"])))
    return dict(lines=sum(len(rows) for _,rows in outputs.values()), eligible=sum(map(len,chapters)),
                joint_lines=sum(v[-1] for group in chapters for _,v in group), budgets=scores, passed=passed)


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]), sort_keys=True, indent=2, allow_nan=False))
