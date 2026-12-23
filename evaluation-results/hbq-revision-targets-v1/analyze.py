"""Compare order-consistent target improvements without assuming a fault."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from pathlib import Path
import sys

from design import canonical, digest, plan, SCHEMA

ARMS = ("cwr","generic")


def decode(data):
    p = plan()
    if digest(canonical(p)) != data["plan"]:
        raise ValueError("Wrong plan")
    groups = defaultdict(lambda: defaultdict(dict))
    fields = SCHEMA["properties"]["results"]["items"]["properties"]
    for row,spec in zip(data["rows"],p["slots"],strict=True):
        if row["slot"] != spec["slot"] or row["prompt_sha256"] != spec["prompt_sha256"]:
            raise ValueError("Prompt or position mismatch")
        root, form, first, _ = row["slot"]
        for i,(source,result) in enumerate(zip(spec["target_arms"],row["results"],strict=True),1):
            if (type(result["number"]) is not int or result["number"] != i or
                    any(result[k] not in fields[k]["enum"] for k in ("original","X","Y"))):
                raise ValueError("Unexpected response")
            own,other = ("X","Y") if first == source else ("Y","X")
            groups[root,form][source,i][first] = (result["original"],result[own],result[other])
    if len(groups)!=12 or sum(map(len,groups.values()))!=47:
        raise ValueError("Incomplete study")
    return groups


def contrast(first,second):
    if "unclear" in (first,second):
        return "unclear"
    return first if first==second else "changed"


def summarize(roots):
    totals = {arm:dict(issues=Counter(), original=Counter(), own=Counter(), other=Counter())
              for arm in ARMS}
    margins = []
    for root in roots:
        counts = {arm:Counter() for arm in ARMS}
        for (source,_), readings in root.items():
            stats = totals[source]
            states = [contrast(a,b) for a,b in zip(readings["cwr"],readings["generic"],strict=True)]
            for field,v in zip(("original","own","other"),states):
                stats[field][v] += 1
            _,own,other = states
            if "unclear" in (own,other):
                outcome = "unclear"
            elif own == other == "better":
                outcome = "both"
            elif own == "better":
                outcome = "own_only"
            elif other == "better":
                outcome = "other_only"
            else:
                outcome = "neither"
            stats["issues"][outcome] += 1
            counts[source][outcome] += 1
        margins.append([F(counts[a]["own_only"]-counts[a]["other_only"],sum(counts[a].values()))
                        for a in ARMS])
    n = len(roots)
    delta = [x-y for x,y in margins]
    omitted = [(sum(delta)-d)/(n-1) for d in delta]
    return dict(roots=n, by_source=totals,
                own_minus_other={a:float(sum(v)/n) for a,v in zip(ARMS,zip(*margins))},
                cwr_minus_generic=float(sum(delta)/n),
                omission_range=[float(min(omitted)),float(max(omitted))])


def analyze(data):
    groups = decode(data)
    return {label:summarize([g for (_,f),g in groups.items() if f in forms])
            for label,forms in dict(clean=("story","poem"),full=("story","poem","excerpt"),
                                    story=("story",),poem=("poem",),excerpt=("excerpt",)).items()}


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_bytes())),indent=2,sort_keys=True))
