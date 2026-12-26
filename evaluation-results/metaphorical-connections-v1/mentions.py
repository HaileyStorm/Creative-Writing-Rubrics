"""Compare both cue directions on matched development pairs."""
from decimal import Decimal
from itertools import combinations
import json
from pathlib import Path
import re
import sys

from analyze import PIN, compare, inputs
from predict import checked, development

CUE_PIN = "d792d64e4b6765f88dec605d9b5e1e2165f99d2176129d90a8af75bde8407e36"
METHODS = ("interaction", "visible", "minimum", "words", "constant", "distinct",
           "cued_mean", "theme_delta", "image_delta")


def shared_prompts(groups):
    """Post-result sensitivity: hold the set of comparable prompts fixed."""
    pairs = {}
    for prompt, group in groups.items():
        strata = {False: [], True: []}
        for (a,x),(b,y) in combinations(group,2):
            if a != b and x["pattern"] == y["pattern"]:
                margin = (a-b)*(x["interaction"]-y["interaction"])
                strata[bool(x["distinct"])].append(
                    (x["index"], y["index"], 1 if margin > 0 else 0 if margin < 0 else .5))
        if all(strata.values()):
            pairs[prompt] = strata

    def gap(omit):
        differences = []
        for strata in pairs.values():
            means = []
            for named in (False, True):
                scores = [s for i,j,s in strata[named] if omit not in (i,j)]
                if not scores:
                    return None
                means.append(sum(scores)/len(scores))
            differences.append(means[1]-means[0])
        return differences

    ids = {i for strata in pairs.values() for g in strata.values() for x,y,_ in g for i in (x,y)}
    deltas = gap(None)
    valid = [sum(v)/len(v) for i in ids if (v := gap(i)) is not None]
    return dict(prompts=len(pairs), named_higher=sum(d > 0 for d in deltas),
                mean_gap=sum(deltas)/len(deltas), poems=len(ids), lost_support=len(ids)-len(valid),
                omit_range=[min(valid),max(valid)] if valid else None)


def analyze(source, original, predictions):
    groups, _, _, _ = inputs(source, original)
    rows = development(source)
    old = json.loads(checked(original, PIN))
    data = json.loads(checked(predictions, CUE_PIN), parse_float=Decimal)
    cues = data.pop("rows")
    if old.pop("rows").keys() != cues.keys() or old != data:
        raise ValueError("Different population or runtime")
    for prompt, group in groups.items():
        terms = prompt.split()
        for _, x in group:
            i = x["index"]
            text = rows[i]["poem"]
            pattern = tuple(len(re.findall(r"\b"+re.escape(w)+r"\b", text, re.I))
                            for w in (terms[0], terms[-1]))
            if sum(pattern) != x["mentions"] or sum(map(bool,pattern)) != x["distinct"]:
                raise ValueError("Different mention counts")
            a, b = cues[i]["theme"], cues[i]["image"]
            u, v = a-x["theme_visible"], b-x["image_visible"]
            x.update(pattern=pattern, presence=tuple(map(bool,pattern)), interaction=(u+v)/2,
                     theme_delta=u, image_delta=v, cued_mean=(a+b)/2)

    reports = {}
    for name, test in {
        "exact": lambda x,y: x["pattern"] == y["pattern"],
        "neither": lambda x,y: x["pattern"] == y["pattern"] == (0,0),
        "named": lambda x,y: x["pattern"] == y["pattern"] != (0,0),
        "presence": lambda x,y: x["presence"] == y["presence"],
        "all": lambda x,y: True,
    }.items():
        result = compare(groups, methods=METHODS, directions=("theme_delta","image_delta"), include=test)
        result["items_in_strict_pairs"] = len({z["index"] for g in groups.values()
            for (a,x),(b,y) in combinations(g,2) if a != b and test(x,y) for z in (x,y)})
        reports[name] = result
    stats = reports["exact"]["methods"]
    passed = (stats["interaction"]["credit"][0] >= .65
              and all(stats[k]["interaction_minus"][0] >= .03 for k in METHODS[1:])
              and all(stats[k]["interaction_minus"][1] > 0 for k in ("visible","words"))
              and all(reports[k]["methods"]["interaction"]["credit"][0] > .5
                      for k in ("neither","named")))
    return dict(reports=reports, passed=passed, exploratory=shared_prompts(groups))


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])), indent=2, sort_keys=True, allow_nan=False))
