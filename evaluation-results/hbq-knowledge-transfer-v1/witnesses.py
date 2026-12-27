"""Separate missing-scene citation choices from verdicts and track actual text."""
from collections import Counter
import json
from pathlib import Path
import sys

from analyze import decode
from design import CASES, packets, TASKS


def witnesses(data):
    panel,_ = decode(data)
    counts = {arm:Counter() for arm in TASKS}
    support = {}
    for row,_,body in packets():
        key = tuple(row["slot"])
        t,n,k,s,arm = key
        v,ids = panel[key]
        lines = [line.split(". ",1)[1] for line in body.splitlines()]
        if len(set(lines))!=6:
            raise ValueError("Ambiguous fragment identity")
        cited = frozenset(lines[i-1] for i in ids if i)
        support[key] = cited
        if k!=2:
            continue
        _,_,variants,template,use,_ = CASES[n]
        witness = template.format(variants[k])
        if use not in lines or witness not in lines:
            raise ValueError("Missing scene mismatch")
        if use not in cited:
            choice = "no_use"
        elif len(cited)==1:
            choice = "use_only"
        elif witness in cited:
            choice = "use_and_other_witness"
        else:
            choice = "use_and_other_fragment"
        counts[arm][v+"_"+choice] += 1
    for (t,n,k,s,arm),cited in support.items():
        label = "absent" if k==2 else "dated"
        for axis,bit,other in (("repeat",t,(1,n,k,s,arm)),("swap",s,(t,n,k,1,arm))):
            if not bit:
                change = "same" if cited==support[other] else "different"
                counts[arm][label+"_"+axis+"_"+change] += 1
    return counts


if __name__=="__main__":
    print(json.dumps(witnesses(json.loads(Path(sys.argv[1]).read_bytes())),indent=2,sort_keys=True))
