"""Exploratory split of the same strict reader pairs by word-count direction."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
import sys

from repeat_metrics import FIRST, READERS, SCALES, load, values


def split(first, second, readers):
    rows = []
    for x,y,z in zip(first, second, readers, strict=True):
        if not x["item_id"] == y["item_id"] == z["item_id"] or x["words"] != y["words"]:
            raise ValueError("Unmatched poem")
        ratings = z["panels"]["all_behavioral"]["ratings_by_reader"]
        if ratings:
            rows.append((Fraction(sum(ratings.values()), len(ratings)), values(x), values(y)))
    buckets = {k: {method: Counter() for method in SCALES}
               for k in ("equal", "longer_preferred", "shorter_preferred")}
    for left,right in combinations(rows,2):
        if left[0] == right[0]:
            continue
        high,low = sorted((left,right), key=lambda x:x[0], reverse=True)
        length = high[1]["words"] - low[1]["words"]
        group = buckets["equal" if not length else
                        "longer_preferred" if length > 0 else "shorter_preferred"]
        for method,c in group.items():
            a,b = (high[i][method]-low[i][method] for i in (1,2))
            c["pairs"] += 1
            c["correct_twice"] += int(min(a,b)>0)
            c["wrong_twice"] += int(max(a,b)<0)
            for name,v in (("first",a), ("second",b)):
                c[name+"_correct"] += int(v>0)
                c[name+"_tied"] += int(v==0)
    if [b["graded"]["pairs"] for b in buckets.values()] != [86,455,238]:
        raise ValueError("Word comparison differs from first report")
    return buckets


def main(original, repeat, reference, repeat_pin):
    if repeat_pin == FIRST:
        raise ValueError("Requires the second reading")
    result = split(load(original,FIRST)["rows"], load(repeat,repeat_pin)["rows"],
                   load(reference,READERS)["case_means"])
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main(*sys.argv[1:])
