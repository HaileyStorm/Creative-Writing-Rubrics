"""Exact split-reader majority agreement, conditional on the saved poetry panel."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys

from combine import REPEAT
from repeat_metrics import FIRST, SCALES, load, matched_inputs

SPLITS = comb(51, 25)


@lru_cache(None)
def split_counts(up, down):
    """Partition labelled 25/26 splits by both within-reader vote margins."""
    neutral = 51 - up - down
    counts = Counter()
    for u in range(up + 1):
        for d in range(down + 1):
            rest = 25 - u - d
            if 0 <= rest <= neutral:
                left, right = u - d, (up - u) - (down - d)
                outcome = ("tie" if not left or not right else "opposite" if left*right < 0
                           else "up" if left > 0 else "down")
                counts[outcome] += comb(up, u)*comb(down, d)*comb(neutral, rest)
    if sum(counts.values()) != SPLITS:
        raise ValueError("Incomplete reader partition")
    return counts


def summarize(rows):
    readers, methods = Counter(), {k: Counter() for k in (*SCALES, "words")}
    for _, _, counts, orders in rows:
        readers.update(counts)
        agree = counts["up"] + counts["down"]
        for k, (a, b) in orders.items():
            if a == b and a:
                right = counts["up" if a > 0 else "down"]
                methods[k].update(right=right, wrong=agree-right)
            else:
                label = "flip" if a*b < 0 else "tie_twice" if a == b else "tie_once"
                methods[k][label] += agree
    total = readers["up"] + readers["down"]
    if not total or any(sum(c.values()) != total for c in methods.values()):
        raise ValueError("Unmatched majority coverage")
    return dict(pairs=len(rows), agree=total/SPLITS, opposite=readers["opposite"]/SPLITS,
                tied=readers["tie"]/SPLITS, methods={
                    k: dict(net=(c["right"]-c["wrong"])/total,
                            **{key: c[key]/SPLITS for key in
                               ("right", "wrong", "flip", "tie_twice", "tie_once")})
                    for k, c in methods.items()})


def analyze(study):
    x, y = study/"predictions-v1.private.json", study/"repeat-v1.private.json"
    first, second, votes, _ = matched_inputs(x, y, study/"reader-means-v1.private.json", REPEAT)
    states = [[r["cwr"]["states"] for r in load(path, pin)["rows"]]
              for path, pin in ((x, FIRST), (y, REPEAT))]
    covered = [i for i, v in enumerate(votes) if v.any()]
    if len(covered) != 40 or votes.shape != (41, 51):
        raise ValueError("Unexpected panel")
    groups = {k: [] for k in ("all", "same_states", "different_states_tied", "other")}
    for i, j in combinations(covered, 2):
        a, b = votes[i], votes[j]
        common = (a > 0) & (b > 0)
        counts = split_counts(int(sum(common & (a > b))), int(sum(common & (a < b))))
        orders = {k: tuple((p[i][k] > p[j][k]) - (p[i][k] < p[j][k])
                           for p in (first, second)) for k in (*SCALES, "words")}
        same = all(s[i] == s[j] for s in states)
        tied = orders["cwr"] == (0, 0)
        if same and not tied:
            raise ValueError("Same verdicts, different score")
        row = i, j, counts, orders
        groups["all"].append(row)
        groups["same_states" if same else "different_states_tied" if tied else "other"].append(row)
    result = {k: summarize(rows) for k, rows in groups.items()}
    types = [r["type"] for r in load(x, FIRST)["rows"]]
    identical = groups["same_states"]
    for name, mask in {
        "within_type": lambda i, j: types[i] == types[j],
        "across_type": lambda i, j: types[i] != types[j],
        "equal_length": lambda i, j: first[i]["words"] == first[j]["words"],
    }.items():
        result["same_states_" + name] = summarize([r for r in identical if mask(*r[:2])])
    subsets = [summarize([r for r in groups["same_states"] if i not in r[:2]])
               for i in covered]
    for k, m in result["same_states"]["methods"].items():
        nets = [s["methods"][k]["net"] for s in subsets]
        m["omit_one_net_range"] = [min(nets), max(nets)]
    return dict(splits=SPLITS, groups=result)


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1])), indent=2, sort_keys=True))
