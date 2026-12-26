"""Compare confidence from the same repeated judgments on identical reader pairs."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys

from combine import REPEAT
from repeat_metrics import FIRST, SCALES, load, matched_inputs, measure

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.repeat_rank_v1 import compare_repeat_methods

BOUNDS = dict(SCALES, concrete=(0,1), interaction=(0,1), imagery=(0,1),
              language=(0,1), residual=(-1,1))


def components(row):
    block = row["cwr"]

    def value(name):
        key = "form.poetry.general_poetry."+name
        state = block["states"][key]
        p = F(str(block["confidence_by_leaf"][key]))
        if state not in ("YES","NO") or not 0 <= p <= 1:
            raise ValueError("Expected assessed component")
        return p if state == "YES" else 1-p

    concrete, interaction = value("image_concrete"), value("image_relation")
    imagery = (concrete+interaction)/2
    control = sum(map(value, ("compression","diction","no_cliche")))/3
    return dict(concrete=concrete, interaction=interaction, imagery=imagery,
                language=control, residual=imagery-control)


def analyze(root):
    x,y = root/"predictions-v1.private.json", root/"repeat-v1.private.json"
    first, second, votes, _ = matched_inputs(x,y,root/"reader-means-v1.private.json",REPEAT)
    panels = []
    for path,pin,rows in ((x,FIRST,first),(y,REPEAT,second)):
        for item,row in zip(load(path,pin)["rows"], rows, strict=True):
            row.update(components(item))
        panels.append({k:{str(i):r[k] for i,r in enumerate(rows)} for k in BOUNDS})
    refs = {str(i): F(int(r.sum()), int((r>0).sum())) if r.any() else None
            for i,r in enumerate(votes)}
    report = compare_repeat_methods(*panels,refs,score_bounds=BOUNDS,baseline="concrete")
    result = measure(first,second,votes,scales=BOUNDS,baseline="imagery")
    if (result["strict"],report["common_items"]) != (779,41):
        raise ValueError("Different matched set")
    for k,row in report["methods"].items():
        observed = row["common"]
        method = result["methods"][k]
        if (observed["ranks"] != method["ranks"] or
                observed["net_stable"] != method["estimates"]["net_stable"]["point"]):
            raise ValueError("Repeat counts disagree")
    result["concrete_to_imagery"] = report["methods"]["imagery"]["common"]["transitions_from_baseline"]
    gaps = result["imagery_minus"]
    result["passed"] = (gaps["concrete"]["net_stable"]["ci95"][0] > 0
                        and all(gaps[k]["net_stable"]["point"]>0 for k in ("language","direct"))
                        and all(gaps["words"][k]["point"]>=0 for k in ("first","second")))
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1])),sort_keys=True,indent=2,allow_nan=False))
