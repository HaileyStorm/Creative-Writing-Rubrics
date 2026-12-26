"""Compare disagreement across instructions with ordinary repeat disagreement."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import sys

from analyze import decode, estimate


def contrast(panel, form, questions):
    switches = Counter()
    within = Counter()
    across = 0
    by_family = []
    for n in range(8):
        excess = 0
        for v in (0, 1):
            for j in questions:
                r, a = [
                    [panel[t, form, n, v, arm][f"q{j}"]["state"] for t in (0, 1)]
                    for arm in ("registry", "audit")
                ]
                between = sum(x != y for x in r for y in a)
                before, after = r[0] != r[1], a[0] != a[1]
                across += between
                within["registry"] += before
                within["audit"] += after
                excess += between - 2 * (before + after)
                if not before and not after and r[0] != a[0]:
                    switches[r[0] + "->" + a[0]] += 1
        by_family.append(Fraction(excess, 8 * len(questions)))
    return dict(cells=16 * len(questions), within=dict(within), across=across,
                stable_switches=dict(switches), excess=estimate(by_family))


def analyze(data):
    panel, design = decode(data)
    result = {}
    for form, bank in design["questions"].items():
        groups = {"target": [1], "other": range(2, 13)}
        groups.update({q["id"]: [j] for j, q in enumerate(bank, 1) if j > 1})
        result[form] = {name: contrast(panel, form, ids) for name, ids in groups.items()}
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_bytes())), indent=2, sort_keys=True))
