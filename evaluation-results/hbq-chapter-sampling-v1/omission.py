"""Stress-test the public chapter diagnostic against known complete drafts."""
from itertools import combinations, product
import json
from pathlib import Path
import sys

from analyze import ALL, PINS, load

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.chapter_sensitivity import chapter_difference_bounds


def analyze():
    drafts = [load(k)["chapter_results"] for k in PINS]

    def roster(draft, chosen):
        return {str(i): {"score": {k: float(v) for k,v in row["score"].items()},
                         "control_state": row["control_state"]} if i in chosen else None
                for i,row in enumerate(draft, 1)}

    full = chapter_difference_bounds(*(roster(d, ALL) for d in drafts))
    results = {}
    for n in ALL:
        subsets = list(combinations(ALL, n))
        thresholds = []
        unknown = disjoint = 0
        for x,y in product(subsets, repeat=2):
            r = chapter_difference_bounds(roster(drafts[0], x), roster(drafts[1], y))
            lo, hi = r["full_mean_bounds"]
            if not lo <= full["full_mean_bounds"][0] <= full["full_mean_bounds"][1] <= hi:
                raise ValueError("Bounds exclude the complete reports")
            unknown += lo <= 0 <= hi
            disjoint += r["paired"] == 0
            if x == y and n < len(ALL):
                thresholds.append(r["remaining_mean_to_tie"])
            if x == y == subsets[0]:
                opening = r
        results[n] = dict(combinations=len(subsets)**2, no_common=disjoint, spanning_zero=unknown,
                          opening=opening, matched=len(subsets),
                          matched_tie_range=[min(thresholds), max(thresholds)] if thresholds else None)
    return dict(inputs=PINS, sizes=results)


if __name__ == "__main__":
    print(json.dumps(analyze(), sort_keys=True, indent=2))
