"""Within-reader changes of reference excerpt for a fixed candidate pair."""
from collections import Counter, defaultdict
import csv
import io
from itertools import combinations
import json
from pathlib import Path
import sys
import zipfile

import numpy as np

from cadence import METHODS, checked, choose, load


def comparisons(root):
    observed = dict(load(root))
    ballots = defaultdict(dict)
    raw = checked(root/"cleaned-corpus-3.zip","53acb993f7fbe507646a35bd302c41a82d5f18b0058898792869e4f19e84b4f3")
    with zipfile.ZipFile(io.BytesIO(raw)) as z,z.open(z.namelist()[0]) as f:
        for r in csv.reader(io.TextIOWrapper(f,encoding="utf-8-sig",newline="")):
            if r[2].casefold()=="true":
                continue
            tri = tuple(r[31:34])
            if not r[9].strip() or r[9] in ballots[tri]:
                raise ValueError("Cannot identify a unique vote")
            ballots[tri][r[9]] = {"2":1,"3":-1}[r[19].strip()]
    if len(observed)!=1680 or {t:list(b.values()) for t,b in ballots.items()}!=observed:
        raise ValueError("Prior corpus join differs")
    groups = defaultdict(list)
    for (a,b,c),votes in ballots.items():
        if len({a,b,c})!=3:
            raise ValueError("Repeated candidate or reference")
        groups[tuple(sorted((b,c)))].append((a,b<c,votes))
    inventory = Counter()
    slots = defaultdict(list)
    for pair,items in groups.items():
        for (a,u,x),(d,v,y) in combinations(items,2):
            if a==d:
                inventory["same_reference"] += 1
                continue
            order = "fixed" if u==v else "swapped"
            inventory[order] += 1
            shared = x.keys() & y.keys()
            if not shared:
                continue
            inventory[order+"_shared"] += 1
            left,right = (1 if bit else -1 for bit in (u,v))
            first = left*choose(a,*(pair if u else pair[::-1]))
            second = right*choose(d,*(pair if v else pair[::-1]))
            for worker in sorted(shared):
                slots[order].append((pair,a,d,left*x[worker],right*y[worker],first,second))
    if inventory!=dict(same_reference=5,fixed=435,swapped=448,fixed_shared=190,swapped_shared=185):
        raise ValueError("Comparison geometry differs")
    return inventory,slots


def summarize(rows,texts):
    pairs,a,b,x,y,p,q = zip(*rows)
    p,q = np.array(p),np.array(q)
    changed = np.array(x)!=np.array(y)
    move = p*q<0
    tied = (p*q==0)
    correct = move & (p==np.array(x)[:,None])
    net = np.where(correct,1,-move.astype(int))*changed[:,None]
    credit = .5+.25*(p*np.array(x)[:,None]+q*np.array(y)[:,None])
    by_pair = defaultdict(list)
    for i,key in enumerate(pairs):
        if changed[i]:
            by_pair[key].append(net[i])
    equal = np.mean([np.mean(group,axis=0) for group in by_pair.values()],axis=0)
    omit = []
    for text in texts:
        keep = [i for i,key in enumerate(pairs) if changed[i] and text not in (*key,a[i],b[i])]
        if not keep:
            raise ValueError("No remaining switches")
        omit.append(net[keep].mean(axis=0))
    omit = np.array(omit)
    methods = {}
    for j,k in enumerate(METHODS):
        def disposition(mask):
            return dict(switched=int(move[mask,j].sum()),any_tie=int(tied[mask,j].sum()),
                        stayed=int((p[mask,j]*q[mask,j]>0).sum()))
        hit = int(correct[changed,j].sum())
        counts = disposition(changed)
        methods[k] = dict(on_switch=counts,on_stay=disposition(~changed),right=hit,
                          opposite=counts["switched"]-hit,right_share=float(hit/changed.sum()),
                          credit=float(credit[:,j].mean()),net=float(net[changed,j].mean()),
                          equal_pair_net=float(equal[j]),
                          omit_one=[float(omit[:,j].min()),float(omit[:,j].max())])
    gap = omit[:,0]-omit[:,METHODS.index("trigram")]
    return dict(slots=len(rows),workers_switched_slots=int(changed.sum()),
                candidate_pairs=len(set(pairs)),pairs_with_switch=len(by_pair),methods=methods,
                cadence_minus_trigram=dict(point=methods["cadence"]["net"]-methods["trigram"]["net"],
                                           omit_one=[float(gap.min()),float(gap.max())]))


def analyze(root):
    inventory,slots = comparisons(root)
    texts = {text for rows in slots.values() for pair,a,b,*_ in rows for text in (*pair,a,b)}
    if len(texts)!=56:
        raise ValueError("Unexpected excerpt count")
    return dict(inventory=inventory,**{k:summarize(rows,texts) for k,rows in slots.items()})


if __name__=="__main__":
    print(json.dumps(analyze(Path(sys.argv[1])),sort_keys=True,indent=2,allow_nan=False))
