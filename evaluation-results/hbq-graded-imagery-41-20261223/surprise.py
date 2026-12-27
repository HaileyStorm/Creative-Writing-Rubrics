"""Transfer source-free word surprise to the existing imagery tie analysis."""
import json
from pathlib import Path
from statistics import mean
import sys

from anchor_strength import measure
from combine import REPEAT
from repeat_metrics import FIRST, DRAWS, SEED, load, matched_inputs

PIN = "48c43e1fa30b81ea9d5ddd0a30da70ee3330ea29071ff92f23b5d7b15506fe98"


def analyze(study,prediction):
    saved = load(prediction,PIN)
    paths = [study/name for name in ("predictions-v1.private.json","repeat-v1.private.json")]
    poems = load(paths[0],FIRST)["rows"]
    for item,score in zip(poems,saved["rows"],strict=True):
        if item["story_sha256"]!=score["source"] or not score["losses"]:
            raise ValueError("Unmatched surprise score")
    first,second,votes,_ = matched_inputs(*paths,study/"reader-means-v1.private.json",REPEAT)
    keep = [i for i in range(len(poems)) if votes[i].any()]
    rows = [(first[i],second[i],mean(saved["rows"][i]["losses"])) for i in keep]

    def compare(equal):
        result = measure(rows,votes[keep],equal)
        result["methods"] = {k.replace("strength","surprise"):v for k,v in result["methods"].items()}
        return result

    out = dict(rated=len(rows),prediction=PIN,draws=DRAWS,seed=SEED,
               runtime={k:v for k,v in saved.items() if k!="rows"},
               all=compare(False),equal=compare(True))
    s = out["all"]["methods"]["graded_surprise"]
    out["screen"] = (min(x["point"] for x in s["minus_base"])>=.02 and
                     min(x["point"] for x in s["minus_length_rule"])>=0 and s["remaining"]["point"]>0)
    return out


if __name__=="__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),indent=2,sort_keys=True,allow_nan=False))
