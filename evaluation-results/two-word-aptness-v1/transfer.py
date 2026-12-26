"""Transfer a simile signal to previously exposed metaphor norms."""
import csv
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from analyze import inputs, compare
from partition import segments

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.visual_anchor import LANCASTER_SHA256, _WORD


def analyze(source, predictions, norms):
    ids, rows, group, methods, targets = inputs(source, predictions)
    if sha256(norms.read_bytes()).hexdigest() != LANCASTER_SHA256:
        raise ValueError("Unexpected norms")
    senses = "Auditory Gustatory Haptic Interoceptive Olfactory Visual".split()
    with norms.open(encoding="utf-8-sig", newline="") as f:
        lex = {r["Word"].casefold(): [r[k+".mean"] for k in senses] for r in csv.DictReader(f)}

    def profile(words):
        return [sum(map(Fraction, column))/len(words) for column in zip(*(lex[w] for w in words))]

    keep, values, missing = [], [], 0
    for n, i in enumerate(ids):
        left, phrase, right = segments(rows[i])
        if not set(phrase) <= lex.keys():
            missing += 1
            continue
        background = {m.group().casefold().replace("’", "'") for m in _WORD.finditer(left+" "+right)}
        context = (background - set(phrase)) & lex.keys()
        if not context:
            continue
        x, y = profile(phrase), profile(context)
        gain = max([0] + [a-b for a,b in zip(x,y)])
        values.append((sum(x)/6, gain, max(x), x[-1], sum(y)/6))
        keep.append(n)
    methods = {k: v[keep] for k,v in methods.items() if k != "isolated"}
    targets = {k: v[keep] for k,v in targets.items()}
    targets["concrete"] = methods["concrete"]
    scores = ("strength", "gain", "peak", "visual", "background")
    methods.update({k: np.array(v, dtype=object) for k,v in zip(scores, zip(*values), strict=True)})
    results = compare(group[keep], methods, targets, scores[:2])
    main = results["aptness_all"]["methods"]
    passed = {k: (main[k]["credit"]["point"] >= .60
                  and all(main[m][k+"_minus"]["point"] >= .03 for m in ("sentence","lift","words"))
                  and main["sentence"][k+"_minus"]["ci95"][0] > 0) for k in scores[:2]}
    return dict(items=len(keep), components=len(set(group[keep])), missing_phrase=missing,
                missing_background=len(ids)-missing-len(keep), results=results, passed=passed,
                support={k: dict(distinct=len(set(methods[k])), floor=int(sum(methods[k]==0)),
                                 ceiling=int(sum(methods[k]==5))) for k in scores})


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path, sys.argv[1:])), sort_keys=True, indent=2, allow_nan=False))
