"""Track the same strict reader pairs across repeated scoring methods."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys

EVIDENCE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EVIDENCE.parent/"src"), str(EVIDENCE/"hbq-cohesentia-repeatability-20261215"),
                str(EVIDENCE/"hbq-graded-imagery-41-20261223")]
from hbqrs.repeat_rank_v1 import compare_repeat_methods
from joint_repeat import source
from repeat_metrics import SCALES, matched_inputs
from combine import REPEAT


def stories(root, repeat):
    files = [repeat/"predictions.private.json", repeat/"prepared-v1/plan.json",
             root/"predictions-v1.private.json", root/"references-v1.private.json"]
    data, plan, first, refs = [source["load"](p, k) for p, k in
                               zip(files, ("repeat", "plan", "first", "reference"), strict=True)]
    bounds = {"canonical": (0, 100), "projection": (0, 1), "direct": (0, 100)}
    readers = {}
    panels = [{k: {} for k in bounds} for _ in range(2)]
    for case, row in zip(plan["cases"], data["rows"], strict=True):
        key = case["sourceKey"]
        n = case["source_ordinal"]-1
        ref = refs["rows"][n]
        if (key in readers or not key == ref["sourceKey"] == first["rows"][n]["sourceKey"]
                or row["ordinal"] != case["ordinal"] or ref["holistic"]["state"] != "accepted"):
            raise ValueError("Invalid story match")
        readers[key] = F(str(ref["holistic"]["consensus"]))
        for panel, prefix in zip(panels, ("first_", "second_")):
            for method in bounds:
                panel[method][key] = F(str(row[prefix+method]))
    return panels, readers, bounds, "canonical"


def poetry(root):
    a, b, votes, _ = matched_inputs(root/"predictions-v1.private.json", root/"repeat-v1.private.json",
                                    root/"reader-means-v1.private.json", REPEAT)
    readers = {str(i): F(int(v.sum()), int((v > 0).sum())) if v.any() else None
               for i, v in enumerate(votes)}
    panels = [{k: {str(i): row[k] for i, row in enumerate(p)} for k in SCALES} for p in (a,b)]
    return panels, readers, SCALES, "cwr"


def compare(panels, readers, bounds, baseline):
    result = compare_repeat_methods(*panels, readers, score_bounds=bounds, baseline=baseline)
    return {k: v["common"]["transitions_from_baseline"]
            for k, v in result["methods"].items() if k != baseline}


if __name__ == "__main__":
    first, repeat, poems = map(Path, sys.argv[1:])
    print(json.dumps(dict(stories=compare(*stories(first, repeat)), imagery=compare(*poetry(poems))),
                     indent=2, sort_keys=True))
