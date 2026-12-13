"""Check coherent ordering and shared ties against an independent direct enumerator."""
from collections import Counter
from fractions import Fraction as F
from itertools import product

from analyze import opening


def direct(rows):
    # Distinct values yield the same extrema as the full entry multiset.
    # Use direct sign of numeric products, without either production table.
    lo, hi = None, None
    n, flags = 0, Counter()
    active = [(i,j) for i in range(len(rows)) for j in range(i) if None not in (rows[i][0],rows[j][0])]
    means = {i: F(sum(a[2]),len(a[2])) for i,a in enumerate(rows)}
    outcomes = {p:set() for p in active}
    for selected in product(*(sorted(set(r[2])) for r in rows)):
        sums = [F(),F()]
        for i,j in active:
            human = selected[i]-selected[j]
            outcomes[i,j].add((human>0)-(human<0))
            for method in range(2):
                cross = human*(rows[i][method]-rows[j][method])
                sums[method] += F(1,2) if cross == 0 else int(cross>0)
        difference = 2*(sums[0]-sums[1])
        lo = difference if lo is None else min(lo,difference)
        hi = difference if hi is None else max(hi,difference)
    for (i,j), signs in outcomes.items():
        n+=1
        if means[i]==means[j]:
            flags["mean_ties"]+=1
            flags["mean_tie_can_become_strict"] += bool(signs-{0})
            flags["mean_tie_can_go_either_direction"] += {-1,1} <= signs
        else:
            direction=1 if means[i]>means[j] else -1
            flags["mean_strict"]+=1
            flags["strict_mean_direction_always_kept"]+=signs=={direction}
            flags["strict_mean_direction_can_reverse"]+=-direction in signs
            flags["strict_mean_direction_can_tie"]+=0 in signs
            flags["strict_mean_direction_can_reverse_and_tie"]+={-direction,0}<=signs
    return n, flags, [lo,hi]


def main():
    # Same missing story appears in four potential pairs (none eligible);
    # the remaining four stories include ties, overlap, opposing scorer
    # ranks and a possible reversal of a strict mean direction.
    rows=[(90,2,(1,1,2,2,5)),(70,4,(2,2,3,3,5)),
          (10,1,(1,1,1,5,5)),(10,2,(1,1,2,2,5)),(None,3,(5,5,5,5,5))]
    actual=opening(rows)
    universe, flags, extrema=direct(rows)
    assert universe==actual["eligible"]==6
    assert flags==actual["counts"]
    assert extrema==actual["delta_extrema"]
    # A reference tie awards two half credits even when predictions oppose.
    tie=opening([(100,1,(3,)*5),(0,5,(3,)*5)])
    assert tie["eligible"]==1 and tie["mean_fixed"]==[1,1] and tie["delta_extrema"]==[0,0]
    print("Invented direct Fraction enumeration matched fixed denominators, exact extrema, stability flags and all-tie case.")


if __name__=="__main__":
    main()
