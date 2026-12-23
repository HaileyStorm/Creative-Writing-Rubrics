"""Does agreement on two grades predict a third grade and the human order?"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
import runpy
import sys

from rank_stability import HERE, PROFILE, READER, sign
from two_pass import BASE


def selection(items, scores, human):
    pairs = list(combinations(sorted(items), 2))
    truth = [sign(human[a] - human[b]) for a, b in pairs]
    if 0 in truth:
        raise ValueError("Expected strict human directions")
    gaps = [[scores[a][i] - scores[b][i] for a, b in pairs] for i in range(5)]
    orders = [[sign(x) for x in row] for row in gaps]
    pair_counts = Counter()
    for h, votes in zip(truth, zip(*orders), strict=True):
        support = votes.count(h)
        against = votes.count(-h)
        pair_counts["ever_shown"] += max(support, against) >= 2
        pair_counts["ever_wrong"] += against >= 2
        pair_counts["ever_correct"] += support >= 2
        pair_counts["unanimous_wrong"] += against == 5
        pair_counts["unanimous_correct"] += support == 5
    totals = {name: Counter() for name in ("agree", "gap")}
    for i, j, k in permutations(range(5), 3):
        selected = [a != 0 and a == b for a, b in zip(orders[i], orders[j])]
        count = sum(selected)
        if not count:
            continue
        magnitudes = list(map(abs, gaps[i]))
        cutoff = sorted(magnitudes, reverse=True)[count-1]
        if not cutoff:
            raise ValueError("Matched selection includes first-pass ties")
        share = Fraction(count - sum(x > cutoff for x in magnitudes), magnitudes.count(cutoff))
        weights = [share if x == cutoff else int(x > cutoff) for x in magnitudes]
        for name, mask in (("agree", selected), ("gap", weights)):
            for w, a, c, h in zip(mask, orders[i], orders[k], truth, strict=True):
                if w:
                    label = "correct" if a == h else "wrong"
                    outcome = "held" if a == c else "tied" if not c else "reversed"
                    totals[name][label+"_"+outcome] += w

    n = totals["agree"].total()
    if n != totals["gap"].total():
        raise ValueError("Unmatched coverage")
    result = dict(planned=60*len(pairs), shown=n, withheld=60*len(pairs)-n,
                  distinct_pairs=len(pairs), pair_counts=pair_counts)
    for name, counts in totals.items():
        rates = {}
        for event, hits in {
            "human_correct": sum(v for key, v in counts.items() if key.startswith("correct")),
            "third_holds": counts["correct_held"] + counts["wrong_held"],
            "correct_and_held": counts["correct_held"],
            "wrong_and_held": counts["wrong_held"],
        }.items():
            rates[event] = float(hits/n) if n else None
        result[name] = dict(counts={key: str(v) for key, v in counts.items()}, rates=rates)
    result["agree_minus_gap"] = {
        key: result["agree"]["rates"][key] - result["gap"]["rates"][key] if n else None
        for key in rates}
    return result


def analyze(root, contract):
    for file, pin in (("analyze.py", READER), ("profile.json", PROFILE), ("rank-stability.json", BASE)):
        if sha256((HERE/file).read_bytes()).hexdigest() != pin:
            raise ValueError("Input differs: "+file)
    prior = json.loads((HERE/"rank-stability.json").read_bytes())["cohorts"]
    profile = json.loads((HERE/"profile.json").read_bytes())
    reader = runpy.run_path(str(HERE/"analyze.py"))
    panel, prompts, cohorts, human, _ = reader["load_inputs"](root.resolve(), contract.resolve(), profile)
    results = {}
    for cohort, items in cohorts.items():
        groups = sorted({prompts[i] for i in items})
        results[cohort] = {}
        for method, scores in panel.items():
            r = selection(items, scores, human)
            base = prior[cohort]["arms"][method]
            if (r["shown"] != 6*base["orders"]["same_strict"] or
                    sum(int(v) for k, v in r["agree"]["counts"].items() if k.startswith("correct"))
                    != 6*base["correct_both"]):
                raise ValueError("Two-grade selection differs from published counts")
            omitted = [selection([i for i in items if prompts[i] != g], scores, human) for g in groups]
            r["omissions_without_orders"] = sum(not x["shown"] for x in omitted)
            for key in ("agree", "gap", "agree_minus_gap"):
                ranges = {}
                for metric in r["agree_minus_gap"]:
                    defined = [x[key] if key == "agree_minus_gap" else x[key]["rates"]
                               for x in omitted if x["shown"]]
                    values = [row[metric] for row in defined]
                    ranges[metric] = [min(values), max(values)] if values else None
                r["omit_prompt_"+key] = ranges
            results[cohort][method] = r
    return dict(cohorts=results, baseline_sha256=BASE, reader_sha256=READER, profile_sha256=PROFILE)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path, sys.argv[1:])), sort_keys=True, indent=2, allow_nan=False))
