"""Matched lexical controls for the eight previously opened quality pairs."""
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import runpy
from statistics import mean

HERE = Path(__file__).resolve().parent


def features(raw):
    words = re.findall(r"\w+", raw.decode("utf8").casefold())
    return {"words": len(words), "ttr": F(len(set(words)), len(words))}


def analyze():
    script = HERE / "reproduce.py"
    if sha256(script.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != (
            "9e390ac090db89b269962ff04ecd641047392dcc053836c1760d107aa2e40d76"):
        raise ValueError("Changed original analysis")
    with redirect_stdout(StringIO()):
        old = runpy.run_path(str(script))
    if old["raw"] != (HERE/"selected-preference-aggregate-v1.json").read_bytes().replace(b"\r\n", b"\n"):
        raise ValueError("Original ballot totals differ")
    # Supply the original projector's helpers, then decode only selected rows.
    old["ns"].update(sha=old["sha"], canonical=old["canon"])
    by_source = defaultdict(list)
    targets = {}
    for ballot in old["planned"]:
        row = old["rows"][ballot["metadata_row_sha256"]]
        by_source[row["source_path"]].append(row)
        if targets.setdefault(ballot["pair_id"],row["target_hash"]) != row["target_hash"]:
            raise ValueError("Pair spans targets")
    values = {}
    for path, rows in by_source.items():
        for key,raw in old["projects"][path].selected_texts(rows).items():
            values[key] = dict(features(raw), cwr=old["pred"]["scores"]["mfa-"+key][0])
    if len(values)!=14 or len(set(targets.values()))!=6:
        raise ValueError("Selected membership differs")
    panels = {}
    for panel in ("expert","lay"):
        methods = defaultdict(list)
        for pair in old["chosen"]:
            pid = pair["pair_id"]
            votes = old["per_pair"][panel,pid]
            a,b = (values[k] for k in pair["excerpt_hashes"])
            if a["cwr"] == b["cwr"] or votes["ties"] or votes["correct"]==votes["incorrect"]:
                raise ValueError("Expected strict scores and majorities")
            n = votes["correct"]+votes["incorrect"]
            for key in a:
                tied = a[key]==b[key]
                agrees = (a[key]>b[key]) == (a["cwr"]>b["cwr"])
                credit = F(1,2) if tied else F(votes["correct" if agrees else "incorrect"],n)
                methods[key].append((targets[pid],n,credit))
        results = {}
        for key,rows in methods.items():
            delta = [(t,p-q) for (t,_,p),(_,_,q) in zip(rows,methods["cwr"],strict=True)]
            omit = [mean(d for t,d in delta if t!=target) for target in set(targets.values())]
            results[key] = dict(equal_pair=float(mean(p for _,_,p in rows)),
                ballot=float(sum(n*p for _,n,p in rows)/sum(n for _,n,_ in rows)),
                majority_right=sum(p>F(1,2) for _,_,p in rows),
                ties=sum(p==F(1,2) for _,_,p in rows),
                minus_cwr=float(mean(d for _,d in delta)),
                omit_target=[float(min(omit)),float(max(omit))])
        panels[panel] = results
    scores = [v["cwr"] for v in values.values()]
    return dict(panels=panels, pairs=8, targets=6, excerpts=14,
                cwr=dict(distinct=len(set(scores)),floor=scores.count(0),ceiling=scores.count(100),
                         near_floor=sum(s<=10 for s in scores),near_ceiling=sum(s>=90 for s in scores)),
                predictions=old["report"]["prediction_sha256"])


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, sort_keys=True, allow_nan=False))
