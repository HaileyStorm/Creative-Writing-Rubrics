"""Compare saved confidence projection with reader means; emit aggregates only."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
PRED = "939f59370272f692ab37552877f92d1576d2d6e86cd432c7b62c2bb93d690d69"
REF = "ff552f4492165b0245a2725c1d2c8b904761b93a68fbd44e6e7ac3ede626df45"

def read(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Source hash differs: " + path.name)
    return raw

def sign(a, b):
    return (a > b) - (a < b)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-dir", type=Path, required=True)
    parser.add_argument("--live-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    pred = json.loads(read(args.study_dir / "predictions-v1.private.json", PRED))
    ref = json.loads(read(args.study_dir / "reader-means-v1.private.json", REF))
    if pred["original_state"] != "completed" or pred["replayed_native_receipts"] != 81 or ref["predictions_sha256"] != PRED:
        raise ValueError("Unexpected source binding")
    rows = []
    for p, r in zip(pred["rows"], ref["case_means"], strict=True):
        if p["case_id"] != r["case_id"] or p["story_sha256"] != r["story_sha256"]:
            raise ValueError("Case mismatch")
        case = args.live_dir / p["case_id"] / "cwr"
        admission = json.loads(read(case.parent / "cwr.admitted.json", p["cwr"]["admission_sha256"]))
        if admission["case"] != p["ordinal"] or admission["arm"] != "cwr" or admission["seal"]["score_sha256"] != p["cwr"]["score_sha256"]:
            raise ValueError("Admission binding differs")
        score = json.loads(read(case / "score.json", p["cwr"]["score_sha256"]))
        verdicts = [json.loads(line) for line in read(case / "verdicts.jsonl", admission["seal"]["verdicts_sha256"]).splitlines() if line.strip()]
        if len(score["domains"]) != 1 or len(verdicts) != 6 or score["status"] != "SCORED":
            raise ValueError("Unexpected scoring")
        questions = {q["question_id"]: q for q in score["domains"][0]["questions"]}
        if set(questions) != set(p["cwr"]["states"]):
            raise ValueError("Leaf bank differs")
        num = den = Fraction()
        for verdict in verdicts:
            q = questions[verdict["question_id"]]
            state = verdict["verdict"]
            if state != q["verdict"] or state != p["cwr"]["states"][verdict["question_id"]] or q["confidence"] != verdict["confidence"]:
                raise ValueError("Verdict differs")
            if state in ("NOT_APPLICABLE", "CANNOT_ASSESS"):
                continue
            c, w = Fraction(str(q["confidence"])), Fraction(str(q["weight"]))
            if state not in ("YES", "NO") or not 0 <= c <= 1 or w <= 0:
                raise ValueError("Unexpected verdict")
            num += w * (c if state == "YES" else 1-c)
            den += w
        mean = r["panels"]["all_behavioral"]["mean_exact"]
        if not den or mean is None or p["direct"]["score"] is None:
            raise ValueError("Incomplete common support")
        rows.append({"confidence": num/den, "canonical": Fraction(str(p["cwr"]["score"])),
                     "direct": Fraction(str(p["direct"]["score"])), "words": Fraction(p["words"]),
                     "reader": Fraction(mean)})
    if len(rows) != 27: raise ValueError("Unexpected cohort")
    # Affine endpoint mapping, not a claim of equivalent scale meanings.
    data = []
    for row in rows:
        truth=(row["reader"]-1)/6
        values={"canonical":row["canonical"]/100,"confidence":row["confidence"],
                "direct":(row["direct"]-1)/6,"midpoint":Fraction(1,2)}
        if not 0 <= truth <= 1 or any(not 0 <= v <= 1 for v in values.values()):
            raise ValueError("Mapped score out of range")
        data.append({key:value-truth for key,value in values.items()})
    methods=("canonical","confidence","direct","midpoint")
    summary={}
    for method in methods:
        errors=[row[method] for row in data]
        summary[method]={"mae":float(sum(map(abs,errors),Fraction())/len(errors)),
                         "signed_bias":float(sum(errors,Fraction())/len(errors)),
                         "above":sum(x>0 for x in errors),"equal":sum(x==0 for x in errors),"below":sum(x<0 for x in errors)}
    rng=Random(20261217);draws={key:[] for key in ("canonical","direct","midpoint")}
    for _ in range(4000):
        sample=[data[rng.randrange(len(data))] for _ in data]
        for key in draws:
            draws[key].append(sum((abs(row["confidence"])-abs(row[key]) for row in sample),Fraction())/len(sample))
    intervals={}
    for key,values in draws.items():
        values.sort();intervals[key]=[float(values[int((len(values)-1)*p)]) for p in (.025,.975)]
    result={"policy":"poetry_confidence_absolute_scale_v1","prediction_sha256":PRED,"reference_sha256":REF,
            "analyzer_sha256":sha256(Path(__file__).read_bytes()).hexdigest(),"cases":len(data),
            "mapping":"CWR / 100; confidence unchanged; direct and reader (score - 1) / 6; midpoint = 0.5.",
            "methods":summary,"bootstrap":{"seed":20261217,"replicates":4000,
            "confidence_minus_mae_percentile_95":intervals,"scope":"Poems resampled; reader means fixed."},
            "limits":["Post-hoc same-source development; not independent confirmation.",
                      "Affine scale alignment is a descriptive assumption, not calibrated probability.",
                      "Reader uncertainty and source selection are not resampled."]}
    output=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    with args.output.open("xb") as f:f.write(output)
    print("sha256",sha256(output).hexdigest());print(json.dumps(summary,sort_keys=True));print("intervals",intervals)

if __name__ == "__main__": main()
