"""Supplement: after a swap, do the cited numbers still name the same text?"""
from collections import Counter
import json
from pathlib import Path
import sys

from analyze import decode
from design import packets


def analyze(data):
    panel,_ = decode(data)
    texts = {}
    for row,_,text in packets():
        key = tuple(row["slot"])
        texts[key] = [line.split(". ",1)[1] for line in text.splitlines()]
        if len(set(texts[key]))!=6:
            raise ValueError("Expected distinct fragments")
    output = {}
    for key,(_,ids) in panel.items():
        t,n,k,s,arm = key
        if s:
            continue
        other = (t,n,k,1,arm)
        other_ids = panel[other][1]
        if sorted(texts[key])!=sorted(texts[other]):
            raise ValueError("Content changed")
        counts = output.setdefault(arm,Counter())
        if 0 in ids or 0 in other_ids:
            counts["incomplete"] += 1
            continue
        a = {texts[key][i-1] for i in ids}
        b = {texts[other][i-1] for i in other_ids}
        positions = "same" if ids==other_ids else "different"
        counts[positions+"_positions_"+str(len(a & b))+"_shared_fragments"] += 1
    return output


if __name__=="__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_bytes())), indent=2, sort_keys=True))
