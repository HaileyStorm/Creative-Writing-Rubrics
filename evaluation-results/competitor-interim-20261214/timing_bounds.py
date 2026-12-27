"""Apply missing-score sensitivity to dated cases only, one pair per fact and order."""
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "order": "edd49e747f1dd1c7774d2778c52c4a0a1b1e91463803cf456e567eb8797735c4",
    "transfer": "990a66d585ab73a43675eb401e9829beaca4df88e563cf4aab8f9390166b9a05",
    "distance": "d3984df370aeb1ad8521e295625e3116aeb0ca84f69bed03d0b659369dc92837",
}


def analyze(compare):
    results = {}
    for study,pin in PINS.items():
        raw = (ROOT/f"hbq-knowledge-{study}-v1"/"results.json").read_bytes().replace(b"\r\n",b"\n")
        if sha256(raw).hexdigest()!=pin:
            raise ValueError("Different scores: "+study)
        methods = {"general":(0,1),"linked":(0,1)}
        passes = [{k:{} for k in methods} for _ in range(2)]
        reference,groups = {},{}
        for row in json.loads(raw)["rows"]:
            t,fact,state,swap,arm = row["slot"]
            if state==2:  # Abstention is correct here, not missing.
                continue
            item = f"{fact}/{swap}/{state}"
            groups[item] = f"{fact}/{swap}"
            reference[item] = 1-state
            passes[t][arm][item] = {"YES":1,"NO":0,"CANNOT_ASSESS":None}[row["scores"]["verdict"]]
        report = compare(*passes,reference,groups=groups,score_bounds=methods,missing_bounds=True)
        results[study] = {k:dict(common=v["common"]["strict_reference_pairs"],
                                 observed=v["available"]["strict_reference_pairs"],
                                 net_stable=v["available"]["net_stable"],
                                 **v["available"]["missing_bounds"])
                          for k,v in report["methods"].items()}
    return results


if __name__=="__main__":
    sys.path.insert(0,str(ROOT.parent/"src"))
    from hbqrs.repeat_rank_v1 import compare_repeat_methods
    print(json.dumps(analyze(compare_repeat_methods),indent=2,sort_keys=True))
