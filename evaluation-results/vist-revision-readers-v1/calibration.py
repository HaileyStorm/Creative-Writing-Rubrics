"""Out-of-group, focal-reader-excluded panel offsets for VIST-Edit."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
import sys

import numpy as np

from analyze import SEED, sign
from design import PINS, TEAMS, read, partition
from panels import interval


def collect(paths):
    groups, _ = partition(paths)
    panels = defaultdict(dict)
    for model, path in zip(PINS, paths, strict=True):
        for row in read(path, model):
            case = model, row["story_id"]
            if groups[case] >= 55 or row["team"] not in TEAMS:
                continue
            panel = panels[case].setdefault(row["team"], {})
            panel[row["workerId"]] = (sum(int(row[k]) for k in ("focused","coherent","detailed")),
                                      int(row["share"]))

    for case, panel in sorted(panels.items()):
        draft, edit = (panel[t] for t in TEAMS)
        for focal in sorted(draft.keys() & edit.keys()):
            h = sign(edit[focal][1]-draft[focal][1])
            a, b = draft.keys()-{focal}, edit.keys()-{focal}
            shared = a & b
            splits = [(x,y) for x,y in product(combinations(sorted(a),2), combinations(sorted(b),2))
                      if shared.intersection(x) == shared.intersection(y)]
            # Residuals have denominator 3 or 4. Accumulate in twelfths.
            totals = defaultdict(Counter)
            support = Counter()
            for other, versions in panels.items():
                if other[0] != case[0] or groups[other] == groups[case]:
                    continue
                for ratings in versions.values():
                    peers = ratings.keys()-{focal}
                    for w in peers & (a ^ b):
                        support[w] += 1
                        for k in (0,1):
                            diff = sum(ratings[w][k]-ratings[p][k] for p in peers)
                            totals[w][k] += diff*(12//(len(peers)-1))
            result = {}
            for k, signal in enumerate(("craft", "share")):
                for adjust in (False, True):
                    # Shared IDs always stay together, so their offsets cancel.
                    def gap(x,y):
                        raw = sum(edit[w][k] for w in y)-sum(draft[w][k] for w in x)
                        if not adjust:
                            return raw
                        return raw - sum(Fraction(totals[w][k]*(1 if w in b else -1),
                                                  12*(support[w]+5))
                                         for w in (set(x) ^ set(y)))

                    full = gap(a,b)
                    left = [gap(x,y) for x,y in splits]
                    orders = np.array([(sign(d),sign(full-d)) for d in left])
                    result[signal+("_adjusted" if adjust else "")] = sign(full), orders
            yield case[0], groups[case], h, result, len(a ^ b), len(support)


def summarize(rows, sample, prior):
    h = np.array([r[2] for r in rows])
    w = sample[:, [r[1] for r in rows]]
    strict = h != 0
    choices = dict(always=np.ones(len(rows), dtype=int), keep=-np.ones(len(rows), dtype=int))
    panels, decisions, utility, transitions = {}, {}, {}, {}
    for name in rows[0][3]:
        choices[name] = np.array([r[3][name][0] for r in rows])
        def agreement(pair):
            a,b = pair.T
            return [(a*b>0).mean(), (a*b<0).mean(), ((a==0)^(b==0)).mean(),
                    ((a==0)&(b==0)).mean(), (a*(a==b)).mean()]
        stable, reverse, one, both, order = np.array([agreement(r[3][name][1]) for r in rows]).T
        panels[name] = dict(stable=float(stable.sum()), reverse=float(reverse.sum()),
                            one_tie=float(one.sum()), both_tied=float(both.sum()),
                            net_stable=interval((w @ (order*h))/(w @ strict)))
        if name in ("craft","share"):
            for key in ("stable","reverse","one_tie","both_tied"):
                if not np.isclose(panels[name][key],prior["methods"][name][key]):
                    raise ValueError("Historical panel counts differ")
        else:
            raw = choices[name.removesuffix("_adjusted")]
            transitions[name] = {label: [int(sum(mask & (h==v))) for v in (1,0,-1)]
                                 for label,mask in (("added",(raw<=0)&(choices[name]>0)),
                                                    ("removed",(raw>0)&(choices[name]<=0)),
                                                    ("added_from_tie",(raw==0)&(choices[name]>0)),
                                                    ("kept_from_tie",(raw==0)&(choices[name]<0)))}

    for name, choice in choices.items():
        use = choice>0
        utility[name] = 100*(w @ (use*h))/w.sum(axis=1)
        d = decisions[name] = dict(better=int(sum(use & (h>0))), equal=int(sum(use & (h==0))),
                                   worse=int(sum(use & (h<0))), missed=int(sum(~use & (h>0))),
                                   ties=int(sum(choice[strict]==0)), net=interval(utility[name]),
                                   credit=float(.5+.5*(choice*h).sum()/strict.sum()))
        if name in ("craft","share"):
            if any(d[k] != prior["decisions"][name+"_full"][k] for k in ("better","equal","worse","missed")):
                raise ValueError("Historical selection differs")
    return dict(slots=len(rows), strict=int(strict.sum()), unmatched_slots=sum(r[4] for r in rows),
                supported=sum(r[5] for r in rows), decisions=decisions, panels=panels, transitions=transitions,
                craft_adjusted_minus={k:interval(utility["craft_adjusted"]-u) for k,u in utility.items()
                                      if k!="craft_adjusted"},
                share_adjusted_minus_raw=interval(utility["share_adjusted"]-utility["share"]))


def analyze(paths):
    rows = list(collect(paths))
    prior = json.loads(Path(__file__).with_name("panels.json").read_bytes())
    sample = np.vstack([np.ones(55), np.random.default_rng(SEED).multinomial(55,[1/55]*55,4000)])
    pooled = summarize(rows,sample,prior["pooled"])
    by = {k:summarize([r for r in rows if r[0]==k],sample,prior["generators"][k]) for k in PINS}
    passed = (all(pooled["craft_adjusted_minus"][k]["ci95"][0]>0 for k in ("craft","always"))
              and all(v["craft_adjusted_minus"]["craft"]["point"]>0 for v in by.values())
              and pooled["panels"]["craft_adjusted"]["net_stable"]["point"] >=
                  pooled["panels"]["craft"]["net_stable"]["point"])
    return dict(pooled=pooled, generators=by, passed=passed)


if __name__ == "__main__":
    print(json.dumps(analyze(sys.argv[1:]), sort_keys=True, indent=2, allow_nan=False))
