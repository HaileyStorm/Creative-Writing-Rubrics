"""Recount order and repeat sensitivity; input is a local receipt projection."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from design import EDIT, SCHEMA, canonical, digest, plan

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.pairwise_order_v1 import reconcile_repeated_orders

ARMS = ("cwr","generic")


def decode(data):
    p = plan()
    if data["plan"] != digest(canonical(p)):
        raise ValueError("Design mismatch")
    groups = defaultdict(dict)
    for row,spec in zip(data["rows"],p["slots"],strict=True):
        if row["slot"] != spec["slot"] or row["prompt_sha256"] != spec["prompt_sha256"]:
            raise ValueError("Request mismatch")
        root,form,first,t = row["slot"]
        edits = dict(zip((first,ARMS[1-ARMS.index(first)]), (row["X"],row["Y"])))
        for e in edits.values():
            if type(e["grounded"]) is not bool or any(
                    e[k] not in EDIT["properties"][k]["enum"] for k in ("change","voice","defect")):
                raise ValueError("Invalid assessment")
        pick = row["choice"]
        if pick not in SCHEMA["properties"]["choice"]["enum"]:
            raise ValueError("Invalid choice")
        choice = dict(zip(("X","Y"),edits)).get(pick,pick)
        if not all(e["grounded"] for e in edits.values()):
            choice = "unsupported"
        groups[root,form][first,t] = choice, edits
    if len(groups)!=12 or any(len(g)!=4 for g in groups.values()):
        raise ValueError("Incomplete panel")
    return groups


def summarize(panel):
    roots, votes, repeats, swaps = (Counter() for _ in range(4))
    arms = {k:Counter() for k in ARMS}
    for g in panel:
        votes.update(x for x,_ in g.values())

        def displayed(first,t):
            winner = g[first,t][0]
            if winner in ARMS:
                return "A" if first == winner else "B"
            return {"unsupported":None, "unclear":"CANNOT_ASSESS", "tie":"TIE"}[winner]

        report = reconcile_repeated_orders(
            displayed("cwr",0), displayed("generic",0),
            forward_repeat=displayed("cwr",1), reverse_repeat=displayed("generic",1))
        roots[{"ORIGINAL_A":"cwr", "ORIGINAL_B":"generic", "TIE":"tie",
               "MIXED":"mixed", "INCOMPLETE":"incomplete"}[report["status"]]] += 1
        repeats.update(report["fixed_order"].values())
        swaps.update(report["swapped_order"])
        for k in ARMS:
            useful = 0
            for _,edits in g.values():
                x = edits[k]
                if not x["grounded"]:
                    arms[k]["unsupported"] += 1
                    continue
                for field in ("change","voice","defect"):
                    arms[k][field+"_"+x[field]] += 1
                useful += (x["change"],x["voice"],x["defect"]) == ("better","kept","no")
            arms[k]["useful_readings"] += useful
            arms[k]["useful_roots"] += useful==4
    n = len(panel)
    unresolved = n-roots["cwr"]-roots["generic"]
    margin = roots["cwr"]-roots["generic"]
    return dict(n=n, roots=roots, votes=votes, repeats=repeats, swaps=swaps, edits=arms,
                worst_best_net_roots=[margin-unresolved,margin+unresolved])


def analyze(data):
    groups = decode(data)
    return {label:summarize([g for (_,f),g in groups.items() if f in forms])
            for label,forms in dict(clean=("story","poem"),full=("story","poem","excerpt"),
                                    story=("story",),poem=("poem",),excerpt=("excerpt",)).items()}


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_bytes())),indent=2,sort_keys=True))
