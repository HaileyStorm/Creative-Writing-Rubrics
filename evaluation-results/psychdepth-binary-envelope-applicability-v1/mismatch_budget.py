"""How many pairs could agree on applicability if k fixed questions changed?"""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys

from reproduce import FREEZE_SHA256, membership, read


def mismatch_sets(freeze, root):
    groups = defaultdict(list)
    keys = None
    for case in read(freeze, FREEZE_SHA256)["cases"]:
        score = read(root / f"case-{case['case']:03d}/cwr-run/score.json", case["score_sha256"])
        mask = membership(score)
        if keys is None:
            keys = set(mask)
        if set(mask) != keys or len({key[-1] for key in keys}) != len(keys):
            raise ValueError("Expected common criteria with unique question IDs")
        groups[case["premise_id"]].append({k[-1] for k in mask if mask[k]})
    return Counter(frozenset(a ^ b) for group in groups.values() for a,b in combinations(group, 2))


def limits(masks, cap=6):
    # Drop unused questions from any proposed set. What remains must be
    # the union of mismatch sets of the pairs it covers. Enumerate just
    # those unions, not the identities of adjustments or proposed verdicts.
    options = {frozenset()}
    for required in masks:
        if len(required) <= cap:
            options |= {old | required for old in options if len(old | required) <= cap}
    best = [0] * (cap+1)
    for chosen in options:
        hit = sum(count for required, count in masks.items() if required <= chosen)
        best[len(chosen)] = max(best[len(chosen)], hit)
    return [max(best[:k+1]) for k in range(cap+1)]


def project(freeze, root):
    masks = mismatch_sets(freeze, root)
    result = dict(freeze_sha256=FREEZE_SHA256, pairs=sum(masks.values()),
                  differing_questions=len(set().union(*masks)),
                  distinct_patterns=len(masks), best_fixed_set=limits(masks),
                  separate_set_per_pair=[sum(v for m,v in masks.items() if len(m)<=k)
                                         for k in range(7)])
    if result["pairs"] != 110 or result["best_fixed_set"][0] != 1:
        raise ValueError("Historical applicability count changed")
    return result


if __name__ == "__main__":
    print(json.dumps(project(*map(Path, sys.argv[1:])), indent=2, sort_keys=True))
