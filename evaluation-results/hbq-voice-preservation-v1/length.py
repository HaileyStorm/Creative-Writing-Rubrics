"""Supplemental shortcut check: no judgment inputs or hidden reference data."""
from collections import Counter
import json
import re

from analyze import BITS, rank
from design import CASES


def analyze():
    methods = dict(word_runs=lambda s:len(re.findall(r"\w+",s.casefold())),
                   whitespace=lambda s:len(s.split()),characters=len)
    out = {}
    for name,size in methods.items():
        counts,rows = Counter(),[]
        for n,c in enumerate(CASES):
            original = size(c["original"].replace("@",c["line"]))
            for replace in BITS:
                line = c["rewrite" if replace else "line"]
                kept,lost = [size(c[k].replace("@",line)) for k in ("kept","lost")]
                a,b = abs(kept-original),abs(lost-original)
                counts[rank(-a,-b)] += 1
                rows.append(dict(family=n,paraphrase=bool(replace),original=original,
                                 kept=kept,lost=lost))
        out[name] = dict(closest=counts,rows=rows)
    return out


if __name__=="__main__":
    print(json.dumps(analyze(),indent=2,sort_keys=True))
