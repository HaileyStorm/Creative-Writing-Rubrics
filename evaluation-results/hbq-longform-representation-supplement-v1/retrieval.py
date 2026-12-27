"""Question-only retrieval from pinned novella text, with independent anchor scoring."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from math import comb, fsum, log
from pathlib import Path
import json
import re
import sys

from access import HANDOFF, read

WIDTH = 150
BUDGET = 4


def terms(text):
    return {s for s in re.findall(r"[^\W\d_]+", text.casefold()) if len(s)>=3}


def grid(text, offset):
    tokens = list(re.finditer(r"\S+",text))
    spans = [(tokens[i].start(),tokens[i+WIDTH-1].end())
             for i in range(offset,len(tokens)-WIDTH+1,WIDTH)]
    return spans,[terms(text[i:j]) for i,j in spans]


def lexical_scores(blocks, question):
    n = len(blocks)
    query = terms(question)
    shared = [block & query for block in blocks]
    df = Counter(t for match in shared for t in match)
    weights = {t:log((1+n)/(1+freq)) for t,freq in df.items()}
    return shared,weights


def select(blocks, question):
    n = len(blocks)
    shared,weights = lexical_scores(blocks,question)

    def best(diverse, exempt=frozenset()):
        selected = []
        used = Counter()
        for _ in range(BUDGET):
            def score(i):
                return fsum(weights[t]/(1+used[t]) for t in sorted(shared[i]))
            winner = max((i for i in range(n) if i not in selected), key=score)
            selected.append(winner)
            if diverse:
                used.update(shared[winner]-exempt)
        return set(selected)

    # Exploratory only: keep capitalized query tokens after the first at full weight.
    names = {t.lower() for t in re.findall("[A-Z][a-z]+",question)[1:]}
    return dict(lead=set(range(BUDGET)), spread={(2*i+1)*n//(2*BUDGET) for i in range(BUDGET)},
                lexical=best(False), diversified=best(True), exploratory_names=best(True,names))


def depth(blocks, question, regions):
    """Post-result: first lexical prefix reaching both regions, varying tie order."""
    shared,weights = lexical_scores(blocks,question)
    scores = [fsum(weights[t] for t in sorted(match)) for match in shared]
    rank = sorted(range(len(scores)),key=lambda i:-scores[i])
    sides = [set(side)-{None} for side in regions]
    threshold = min(max(scores[i] for i in side) for side in sides)
    needed = [side for side in sides if max(scores[i] for i in side)==threshold]
    tied = {i for i,x in enumerate(scores) if x==threshold}
    above = sum(x>threshold for x in scores)
    first = 1 if tied.intersection(*needed) else 2
    last = len(tied)-min(len(tied & side) for side in needed)+1
    return dict(earliest=above+first, latest=above+last,
                observed=1+max(min(rank.index(i) for i in side) for side in sides))


def locate(spec, source, text, spans):
    windows = []
    for a,b in spec["context_windows_char"]:
        if windows and windows[-1][1]==a:
            windows[-1] = (windows[-1][0],b)
        else:
            windows.append((a,b))
    offset = source["narrative_char"][0]
    cases = [[] for _ in windows]
    missing = Counter()
    for anchor in source["anchors"]:
        if anchor["id"] not in spec["anchors"]:
            continue
        i,j = anchor["char"]
        k, = [k for k,(lo,hi) in enumerate(windows) if lo<=i<j<=hi]
        i,j = i-offset,j-offset
        if text[i:j]!=anchor["quote"]:
            raise ValueError("Anchor does not match narrative")
        block = next((z for z,(lo,hi) in enumerate(spans) if lo<=i<j<=hi),None)
        if block is None:
            missing["edge" if i<spans[0][0] or j>spans[-1][1] else "boundary"] += 1
        cases[k].append(block)
    if not all(cases) or sum(map(len,cases))!=len(spec["anchors"]):
        raise ValueError("Incomplete regions")
    return cases,missing

def coverage(regions,n,picks=None):
    targets = [z for side in regions for z in side]
    if picks is not None:
        if len(picks)!=BUDGET or not picks<=set(range(n)):
            raise ValueError("Invalid selection")
        return (sum(z in picks for z in targets), int(all(z in picks for z in targets)),
                int(all(picks.intersection(side) for side in regions)))
    # Uniform selection. Regions may share a block.
    total = comb(n,BUDGET)
    def miss(ids):
        return Fraction(comb(n-len(set(ids)-{None}),BUDGET),total)
    required = len(set(targets))
    complete = (Fraction(comb(n-required,BUDGET-required),total)
                if None not in targets and required<=BUDGET else Fraction())
    hit = 1-miss(regions[0])
    if len(regions)==2:
        hit += miss(targets)-miss(regions[1])
    return (Fraction(BUDGET*(len(targets)-targets.count(None)),n),complete,hit)


def measure(base, handoff, offset):
    results = {}
    missed = Counter()
    impossible = Counter()
    sizes = []
    depths = []
    rescued = 0
    for source in handoff["sources"]:
        raw = (base/"narratives"/source["file"]).read_bytes()
        if sha256(raw).hexdigest()!=source["narrative_sha256_utf8"]:
            raise ValueError("Narrative differs")
        text = raw.decode()
        spans,blocks = grid(text,offset)
        n = len(blocks)
        sizes.append(n)
        specs = [c for c in handoff["case_proposals"] if c["source"]==source["file"]]
        choices = [select(blocks,c["question"]) for c in specs]
        if len(choices)!=3:
            raise ValueError("Unexpected question count")
        for i,c in enumerate(specs):
            regions,missing = locate(c,source,text,spans)
            missed.update(missing)
            required = set(z for side in regions for z in side)
            impossible["all"] += None in required or len(required)>BUDGET
            if len(regions)==2:
                impossible["both"] += any(set(side)=={None} for side in regions)
                if all(set(side)-{None} for side in regions):
                    depths.append(depth(blocks,c["question"],regions))
            scores = {k:coverage(regions,n,v) for k,v in choices[i].items()}
            restored = ((choices[i]["lexical"]-choices[i]["diversified"]) &
                        choices[i]["exploratory_names"])
            rescued += sum(z in restored for side in regions for z in side)
            scores["uniform"] = coverage(regions,n)
            for key in ("lexical","diversified"):
                controls = [coverage(regions,n,p[key]) for j,p in enumerate(choices) if j!=i]
                scores[key+"_other"] = [Fraction(sum(pair),2) for pair in zip(*controls)]
            for key,(hits,complete,both) in scores.items():
                row = results.setdefault(key,dict(anchors=0,complete=0,paired=[]))
                row["anchors"] += hits
                row["complete"] += complete
                if len(regions)==2:
                    row["paired"].append(both)
    methods = {}
    for key,r in results.items():
        if len(r["paired"])!=5:
            raise ValueError("Unexpected paired coverage")
        methods[key] = dict(anchors=float(r["anchors"]), complete=float(r["complete"]),
                            both=float(sum(r["paired"])))
    gaps = {}
    for method,control in (("diversified","lexical"),("lexical","lexical_other"),
                           ("diversified","diversified_other")):
        diffs = [a-b for a,b in zip(results[method]["paired"],results[control]["paired"],strict=True)]
        leave = [float((sum(diffs)-d)/4) for d in diffs]
        gaps[method+"_minus_"+control] = dict(rate=float(sum(diffs)/5), omit=[min(leave),max(leave)])
    return dict(blocks=sizes, missed=missed, impossible=impossible, methods=methods, gaps=gaps,
                exploratory_recovered=rescued,
                exploratory_lexical_depth=sorted(depths,key=lambda x:x["observed"]))


def analyze(base):
    handoff = read(base/"source-index/agent-handoff.json",HANDOFF)
    main, shifted = [measure(base,handoff,s) for s in (0,75)]
    a,b = main["methods"], shifted["methods"]
    candidate = a["diversified"]
    ok = (candidate["both"]>=3 and candidate["both"]>a["lexical"]["both"]
          and candidate["both"]>a["diversified_other"]["both"]
          and candidate["anchors"]>=a["lexical"]["anchors"]
          and b["diversified"]["both"]>=b["lexical"]["both"])
    return dict(handoff=HANDOFF, primary=main, shifted=shifted,
                decision="advance for review" if ok else "do not advance")


if __name__=="__main__":
    print(json.dumps(analyze(Path(sys.argv[1])),sort_keys=True,indent=2))
