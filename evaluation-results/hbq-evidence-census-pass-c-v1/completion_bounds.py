"""Sensitivity only: enumerate one unobserved module without admitting scores."""
from itertools import product
import json
from pathlib import Path
import sys

from profile_comparison import JOIN, RULES, direction, project, reconstruct


def analyze(root, ledger):
    data = reconstruct(root, ledger)
    weights, banks, scores, pairs = data.weights, data.banks, data.scores, data.pairs
    target, = (key for key, bank in banks.items() if len(bank) == 39)
    partial = banks[target]
    missing = sorted(weights.keys() - partial.keys())
    module, = {weights[q][0] for q in missing}
    if len(missing) != 8 or any(weights[q][0] == module for q in partial) or len(pairs) != 12:
        raise ValueError("Expected exactly one absent eight-question module")

    def metrics(row, rule):
        def point(item, phase):
            key = "sol", item, phase
            return (row if key == target else scores[key])[rule]

        right = wrong = flips = credit2 = 0
        for _, a, b, truth in pairs:
            x, y = (truth * direction(point(a,t), point(b,t)) for t in ("main","repeat"))
            right += x == y == 1
            wrong += x == y == -1
            flips += x*y < 0
            credit2 += 1+y
        return dict(repeat_half_points=credit2, right_twice=right, wrong_twice=wrong,
                    flips=flips, tied_either=12-right-wrong-flips, net_count=right-wrong)

    ranges = {}
    for states in product(("YES","NO","excluded"), repeat=len(missing)):
        if all(x == "excluded" for x in states):
            continue
        row = project(partial | dict(zip(missing,states)), weights, data.plan, data.profile)
        results = {rule: metrics(row, rule) for rule in RULES}
        for rule in RULES[1:]:
            results[rule+"_minus_baseline"] = {
                k: v-results["baseline"][k] for k,v in results[rule].items()}
        for key, values in results.items():
            for k,v in values.items():
                bounds = ranges.setdefault(key, {}).setdefault(k, [v,v])
                bounds[:] = min(v,bounds[0]), max(v,bounds[1])
    return dict(census_join=JOIN, module=module, pairs=len(pairs), ranges=ranges)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path, sys.argv[1:])), indent=2, sort_keys=True, allow_nan=False))
