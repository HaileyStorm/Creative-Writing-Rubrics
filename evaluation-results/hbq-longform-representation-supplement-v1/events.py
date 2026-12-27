"""Fixed-budget retrieval from questions or existing agent-authored event notes."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
import re
from statistics import mean
import sys

from retrieval import BUDGET, HANDOFF, coverage, grid, lexical_scores, locate, read, select


def words(text):
    return re.findall(r"[^\W\d_]+", text.casefold())


def inputs(question, assertions, triples, counts):
    seq = [t for t in words(question) if len(t)>=3]
    cut = len(seq)//2
    masked = []
    for text in assertions:
        tokens = words(text)
        remove = set()
        for i in range(len(tokens)-2):
            if tuple(tokens[i:i+3]) in triples:
                remove.update((i,i+1,i+2))
        counts["assertions"] += 1
        counts["words"] += len(tokens)
        counts["removed"] += len(remove)
        masked.append(" ".join(t for i,t in enumerate(tokens) if i not in remove))
    return dict(question=[" ".join(seq[:cut])," ".join(seq[cut:])],
                notes=assertions, masked=masked)


def choose(blocks, parts):
    def rank(query):
        shared,weights = lexical_scores(blocks,query)
        scores = [fsum(weights[t] for t in sorted(s)) for s in shared]
        order = sorted(range(len(scores)),key=lambda i:-scores[i])
        return order,[i for i in order if scores[i]>0]

    pooled,_ = rank(" ".join(parts))
    queues = [rank(q)[1] for q in parts]

    def separate(order):
        picks = set()
        for queue in order:
            best = next((i for i in queue if i not in picks),None)
            if best is not None:
                picks.add(best)
        for i in pooled:
            if len(picks)==BUDGET:
                break
            picks.add(i)
        return picks

    return dict(pooled=set(pooled[:BUDGET]), separate=separate(queues), reverse=separate(reversed(queues)))


def summarize(rows):
    links = [r[2] for r in rows if r[3]]
    if len(links)!=5 or len(rows)!=6:
        raise ValueError("Unexpected case count")
    return dict(anchors=sum(r[0] for r in rows), complete=sum(r[1] for r in rows),
                both=sum(links))


def compare(rows,baseline):
    gaps = [a[2]-b[2] for a,b in zip(rows,baseline,strict=True) if a[3]]
    omit = [mean(gaps[:i]+gaps[i+1:]) for i in range(len(gaps))]
    return dict(rate=mean(gaps), omit=[min(omit),max(omit)])


def measure(base, handoff, offset):
    counts = Counter()
    results = defaultdict(lambda:defaultdict(list))
    for source in handoff["sources"]:
        raw = (base/"narratives"/source["file"]).read_bytes()
        if sha256(raw).hexdigest()!=source["narrative_sha256_utf8"]:
            raise ValueError("Narrative differs")
        text = raw.decode()
        tokens = words(text)
        triples = set(zip(tokens,tokens[1:],tokens[2:]))
        spans,blocks = grid(text,offset)
        specs = [s for s in handoff["case_proposals"] if s["source"]==source["file"]]
        selections = []
        for case in specs:
            assertions = [r["assertion"] for r in case["minimal_map"]]
            queries = inputs(case["question"],assertions,triples,counts)
            picks = {key:choose(blocks,q) for key,q in queries.items()}
            if picks["question"]["pooled"]!=select(blocks,case["question"])["lexical"]:
                raise ValueError("Baseline changed")
            selections.append(picks)
        for i,spec in enumerate(specs):
            regions,_ = locate(spec,source,text,spans)
            for key,methods in selections[i].items():
                for method,picked in methods.items():
                    scores = coverage(regions,len(blocks),picked)
                    other = [coverage(regions,len(blocks),s[key][method])
                             for j,s in enumerate(selections) if i!=j]
                    results[key][method].append((*scores,len(regions)==2))
                    results[key][method+"_other"].append((*map(mean,zip(*other)),len(regions)==2))
    out = {}
    for key,methods in results.items():
        out[key] = {k:summarize(rows) for k,rows in methods.items()}
        for method in ("separate","reverse"):
            out[key][method+"_minus_pooled"] = compare(methods[method],methods["pooled"])
    return dict(mask=counts, **out)


def analyze(base):
    handoff = read(base/"source-index/agent-handoff.json",HANDOFF)
    primary,shifted = [measure(base,handoff,i) for i in (0,75)]
    notes = primary["notes"]
    passed = (notes["separate"]["both"]>=3 and
              notes["separate"]["both"]>notes["separate_other"]["both"] and
              notes["reverse_minus_pooled"]["rate"]>0 and
              all(row["separate_minus_pooled"]["rate"]>0
                  for row in (notes,primary["masked"],shifted["notes"])))
    return dict(handoff=HANDOFF,primary=primary,shifted=shifted,
                decision="advance for testing" if passed else "do not advance")


if __name__=="__main__":
    print(json.dumps(analyze(Path(sys.argv[1])),indent=2,sort_keys=True,allow_nan=False))
