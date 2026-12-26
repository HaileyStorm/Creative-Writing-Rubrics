"""Do the citations locate a designed change, even when the judgment misses it?"""
from collections import Counter
from difflib import SequenceMatcher
from fractions import Fraction
import json
from pathlib import Path
import sys

from analyze import decode, estimate, target
from design import packets


def regions():
    texts = {}
    for row, _, text in packets():
        _, form, n, version, _ = row["slot"]
        key = form, n, version
        lines = text.splitlines()
        if texts.setdefault(key, lines) != lines:
            raise ValueError("Inconsistent presentation")
    changed = {}
    for form, n, v in texts:
        if v:
            continue
        a, b = texts[form,n,0], texts[form,n,1]
        diffs = [op for op in SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
                 if op[0] != "equal"]
        if len(diffs) != 1 or diffs[0][0] != "replace":
            raise ValueError("Expected one replaced block per pair")
        _, i, j, k, l = diffs[0]
        changed[form,n,0] = range(i+1, j+1)
        changed[form,n,1] = range(k+1, l+1)
    return texts, changed


def guess(texts, changed, form, held):
    # Choose a fixed offset from either end using only the other families.
    train = [k for k in texts if k[0] == form and k[1] != held]
    rules = [(i, reverse) for i in range(1, 1+max(len(texts[k]) for k in train))
             for reverse in (False, True)]

    def line(key, rule):
        offset, reverse = rule
        return len(texts[key])+1-offset if reverse else offset

    best = max(rules, key=lambda r: sum(line(k,r) in changed[k] for k in train))
    return [line((form,held,v), best) for v in (0,1)]


def controls(texts, changed, form):
    keys = sorted(k for k in texts if k[0] == form)
    position = {n:guess(texts, changed, form, n) for n in range(8)}
    longest = {k:max(range(1, len(texts[k])+1), key=lambda i:len(texts[k][i-1])) for k in keys}
    return {
        "position": [int(position[k[1]][k[2]] in changed[k]) for k in keys],
        "third_from_end": [int(len(texts[k])-2 in changed[k]) for k in keys],
        "longest": [int(longest[k] in changed[k]) for k in keys],
        "uniform": [Fraction(len(changed[k]), len(texts[k])) for k in keys],
    }


def analyze(data):
    panel, design = decode(data)
    texts, changed = regions()
    result = {}
    for form, intents in design["intent"].items():
        baselines = controls(texts, changed, form)
        methods = {}
        for arm in design["schema"]:
            rows = []
            for n, kind in enumerate(intents):
                passed = True
                hits = []
                for v in (0,1):
                    readings = [panel[t,form,n,v,arm] for t in (0,1)]
                    expected = "NO" if v and kind == "loss" else "YES"
                    passed &= all(target(r) == expected for r in readings)
                    lines = [r["line"] if arm == "direct" else r["q1"]["line"] for r in readings]
                    a,b = [int(line in changed[form,n,v]) for line in lines]
                    hits.append((a,b,int(lines[0] == lines[1])))
                rows.append((passed, hits))
            methods[arm] = {}
            for kind in ("loss","preserve","all"):
                ids = [n for n,k in enumerate(intents) if kind in (k,"all")]
                hit = [pair for n in ids for pair in rows[n][1]]
                joint = Counter()
                for n in ids:
                    success, locators = rows[n]
                    complete = all(a and b for a,b,_ in locators)
                    joint[("success" if success else "miss") + ("_located" if complete else "_partial_or_none")] += 1
                gap = {}
                for name, values in baselines.items():
                    gaps = [sum(Fraction(a+b, 4)-Fraction(values[2*n+v], 2)
                                for v,(a,b,_) in enumerate(rows[n][1])) for n in ids]
                    gap[name] = estimate(gaps)
                methods[arm][kind] = dict(
                    texts=len(hit), hits=[sum(row[t] for row in hit) for t in (0,1)],
                    both=sum(a*b for a,b,_ in hit), same_line=sum(c for _,_,c in hit),
                    same_line_off_change=sum(c*(1-a) for a,_,c in hit),
                    families=joint, mean_hit_minus=gap)
        result[form] = dict(
            changed_lines=Counter(len(changed[k]) for k in texts if k[0] == form),
            baseline_hits={name:float(sum(vals)) for name,vals in baselines.items()},
            methods=methods)
    return result


if __name__ == "__main__":
    if sys.argv[1:] == ["--controls"]:
        texts, changed = regions()
        result = {f:{k:float(sum(vals)) for k,vals in controls(texts, changed, f).items()}
                  for f in sorted({key[0] for key in texts})}
    else:
        result = analyze(json.loads(Path(sys.argv[1]).read_bytes()))
    print(json.dumps(result, indent=2, sort_keys=True))
