"""Do changes to a critic's quoted wording predict gains over the other edit?"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from statistics import mean

from analyze import decode, contrast
from design import packets


def changed(quote, text, lexical):
    if not lexical:
        return quote not in text
    tokens = lambda s: re.findall(r"\w+", s.casefold())
    q, t = tokens(quote), tokens(text)
    if not q:
        raise ValueError("No word in quote")
    return not any(t[i:i+len(q)] == q for i in range(len(t)-len(q)+1))


def summarize(rows):
    counts = defaultdict(Counter)
    roots = defaultdict(list)
    for root, own, other, a, b in rows:
        label = ("both" if other else "own") if own else ("other" if other else "neither")
        counts[label]["issues"] += 1
        for arm, state in (("own",a), ("other",b)):
            counts[label][arm+"_"+state] += 1
        if own != other:
            x,y = (a,b) if own else (b,a)
            roots[root].append(int(x=="better") - int(y=="better"))
            counts[label]["gain_"+("both" if x==y=="better" else "changed" if x=="better"
                                  else "retained" if y=="better" else "neither")] += 1
    points = [mean(v) for v in roots.values()]
    omit = [mean(points[:i]+points[i+1:]) for i in range(len(points))] if len(points)>1 else []
    return dict(issues=len(rows), cells=counts, discordant_roots=len(points),
                gain_gap=mean(points) if points else None, omit=[min(omit),max(omit)] if omit else None)


def analyze(data, lexical):
    groups = decode(data)
    panels = defaultdict(list)
    for spec, _, payload in packets():
        root, form, first, cycle = spec["slot"]
        if cycle:
            continue
        for arm, task in zip(spec["target_arms"], payload["questions"], strict=True):
            responses = groups[root,form][arm,task["number"]]
            _, a, b = [contrast(x,y) for x,y in zip(responses["cwr"],responses["generic"],strict=True)]
            own,other = ("X","Y") if arm==first else ("Y","X")
            row = (root, changed(task["quote"],payload[own],lexical),
                   changed(task["quote"],payload[other],lexical), a, b)
            panels[form].append(row)
            if form != "excerpt":
                panels["clean"].append(row)
    return {key:summarize(rows) for key,rows in panels.items()}


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("result.json").read_bytes())
    print(json.dumps({k:analyze(data,v) for k,v in (("exact",False), ("lexical",True))},
                     sort_keys=True, indent=2, allow_nan=False))
