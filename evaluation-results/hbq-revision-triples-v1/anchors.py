"""Compare preservation-anchor wording with other windows in the same draft."""
from collections import Counter
from fractions import Fraction
from itertools import chain
import json
from pathlib import Path
import re
from statistics import mean

from analyze import ARMS, decode
from design import api

RESULT = "d44a9627d35e218d0d6fc30f921b3490a038f2b38da707162d2f68e179216763"


def words(text):
    return tuple(re.findall(r"\w+",text.casefold()))


def windows(tokens,n):
    return [tokens[i:i+n] for i in range(len(tokens)-n+1)]


def measure(drafts,quotes,readings):
    original = words(drafts["original"])
    blocked = set()
    for quote in quotes:
        target = words(quote)
        matches = [i for i,w in enumerate(windows(original,len(target))) if w==target]
        start, = matches
        blocked.update(range(start,start+len(target)))
    result = {}
    for arm in ARMS:
        edit = words(drafts[arm])
        retained,controls = [],[]
        for quote in quotes:
            target = words(quote)
            n = len(target)
            candidates = [w for i,w in enumerate(windows(original,n))
                          if blocked.isdisjoint(range(i,i+n))]
            if len(candidates)<76:
                raise ValueError("Unexpected control support")
            observed = set(windows(edit,n))
            retained.append(target in observed)
            controls.append(Fraction(sum(w in observed for w in candidates),len(candidates)))
        ratings = [edits[arm] for _,edits in readings.values()]
        if len(ratings)!=4 or not all(r["grounded"] for r in ratings):
            raise ValueError("Incomplete assessment")
        raw = Fraction(sum(retained),len(retained))
        result[arm] = dict(raw=raw,control=mean(controls),adjusted=raw-mean(controls),
                           retained=retained,literal=sum(q in drafts[arm] for q in quotes),
                           voice=all(r["voice"]=="kept" for r in ratings),
                           defect=any(r["defect"]=="yes" for r in ratings),
                           useful=all((r["change"],r["voice"],r["defect"])==("better","kept","no")
                                      for r in ratings))
    return result


def summarize(rows):
    edits = list(chain.from_iterable(row.values() for row in rows))
    out = dict(drafts=len(rows),anchors=sum(len(r["cwr"]["retained"]) for r in rows),
               pairs=Counter(),by_edit={},differences={})
    for arm in ARMS:
        out[arm] = dict(literal=sum(r[arm]["literal"] for r in rows),
                        kept=sum(sum(r[arm]["retained"]) for r in rows))
    for r in rows:
        for a,b in zip(*(r[k]["retained"] for k in ARMS),strict=True):
            out["pairs"]["both" if a and b else "cwr" if a else "generic" if b else "neither"] += 1
    for field in ("raw","control","adjusted"):
        for arm in ARMS:
            out[arm][field] = float(mean(r[arm][field] for r in rows))
        gaps = [r["cwr"][field]-r["generic"][field] for r in rows]
        omit = [float(mean(gaps[:i]+gaps[i+1:])) for i in range(len(rows))]
        out["differences"][field] = dict(point=float(mean(gaps)),omit_one=[min(omit),max(omit)])
    for name,kept in (("intact",True),("changed",False)):
        subset = [e for e in edits if all(e["retained"])==kept]
        out["by_edit"][name] = dict(edits=len(subset),**{k:sum(e[k] for e in subset)
                                                        for k in ("voice","defect","useful")})
    return out


def analyze():
    data = api["read"](api["DEVELOPMENT"]/"originals-development.json",api["PINS"]["originals"])
    quotes = {r["root_id"]:[a["quote"] for a in r["preservation_anchors"]] for r in data["drafts"]}
    ratings = decode(api["read"](Path(__file__).with_name("result.json"),RESULT))
    rows = {(k,f):measure(d,quotes[k],ratings[k,f]) for k,f,_,_,d in api["inputs"]()}
    if rows.keys()!=ratings.keys():
        raise ValueError("Unexpected development set")
    return {name:summarize([r for (_,form),r in rows.items() if form in forms])
            for name,forms in {"clean":("story","poem"),"story":("story",),
                               "poem":("poem",),"exception":("excerpt",)}.items()}


if __name__=="__main__":
    print(json.dumps(analyze(),sort_keys=True,indent=2,allow_nan=False))
