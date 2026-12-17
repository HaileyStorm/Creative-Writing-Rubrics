"""Post-result Q1–Q3 sensitivity on the existing Ludic matched cohort."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile
import csv
import json
import runpy
import sys

HERE = Path(__file__).resolve().parent
if len(sys.argv) != 3:
    raise SystemExit("usage: analyze.py RESEARCH_ROOT OUTPUT_JSON")
ROOT = Path(sys.argv[1]).resolve()
DEST = Path(sys.argv[2]).resolve()
PREVIOUS = HERE.parent / "ludic-three-cohort-playability-20261217" / "analyze.py"
PREVIOUS_SHA = "ee6ca566cd89700c01eb7b9bcde948ba7575ac7287882e9fc6497cc7cf245eb2"
PLAN_SHA = "0f9722219c8d4ccfcfd6cf50de0ae53a028044b75aeec0d3b4d7520fb308e9df"

def digest(data):
    return sha256(data).hexdigest()

def sign(a, b):
    return (a > b) - (a < b)

def main():
    here = HERE
    if digest((here / "PLAN.md").read_bytes()) != PLAN_SHA:
        raise ValueError("Plan changed")
    if digest(PREVIOUS.read_bytes()) != PREVIOUS_SHA:
        raise ValueError("Published analyzer changed")
    sys.argv = [str(PREVIOUS), str(ROOT), "unused.json"]
    old = runpy.run_path(str(PREVIOUS), run_name="ludic_previous")
    get, index, rat = old["get"], old["index"], old["rat"]
    p1, r1 = (json.loads(get(x)) for x in ("first_prediction", "first_reference"))
    p2, r2 = (json.loads(get(x)) for x in ("second_prediction", "second_reference"))
    p3, l3, r3 = (json.loads(get(x)) for x in ("third_prediction", "third_lpi", "third_reference"))
    rows = {}
    def add(item, q4, cwr, direct, lpi, words):
        if item in rows or any(x is None for x in (q4, cwr, direct, lpi, words)):
            raise ValueError("Duplicate or incomplete matched row")
        rows[item] = {"overall": rat(q4), "methods": tuple(map(rat, (cwr, direct, lpi, words)))}
    for p in p1["cases"]:
        r = index(r1["cases"])[p["item_id"]]
        if r["reference_state"] == "eligible" and all(x is not None for x in (r["overall_mean_fraction"], p["canonical"], p["direct"], r["author_lpi"], p["word_count"])):
            add(p["item_id"], r["overall_mean_fraction"], p["canonical"], p["direct"], r["author_lpi"], p["word_count"])
    second_r, second_lpi = index(r2["rows"]), index(p2["source_lpi"])
    for p in p2["rows"]:
        item = p["item_id"]; r = second_r.get(item); metric = second_lpi[item]
        if r and r["reference_state"] == "eligible" and all(x is not None for x in (r["overall_mean_fraction"], p["cwr"]["score"], p["direct"]["score"], metric["author_lpi"], p["words"])):
            add(item, r["overall_mean_fraction"], p["cwr"]["score"], p["direct"]["score"], metric["author_lpi"], p["words"])
    third_r, third_lpi = index(r3["cases"]), index(l3["cases"])
    for p in p3["cases"]:
        item = p["item_id"]; r = third_r[item]; metric = third_lpi[item]
        if r["state"] == "eligible":
            add(item, r["mean"], p["canonical"], p["direct"], metric["author_lpi"], p["word_count"])
    if len(rows) != 105:
        raise ValueError("Prior matched population changed")
    with ZipFile(BytesIO(get("source"))) as z:
        meta_name = next(n for n in z.namelist() if n.endswith("/data/backstories_human_rated.jsonl"))
        metadata = index([json.loads(line) for line in z.read(meta_name).splitlines() if line.strip()])
        ratings_name = next(n for n in z.namelist() if n.endswith("/data/human_ratings.csv"))
        raw = z.read(ratings_name)
    for item in rows:
        rows[item]["generator"] = metadata[item]["generator"]
    reader = csv.DictReader(StringIO(raw.decode("utf-8-sig"), newline=""))
    cols = ("openness", "conflict", "burden", "overall")
    if not set(("item_id", "rater_id") + cols) <= set(reader.fieldnames or ()):
        raise ValueError("Source columns changed")
    values = {item: {q: {} for q in cols} for item in rows}
    invalid = {item: set() for item in rows}
    for record in reader:
        item = record["item_id"]
        if item not in rows:
            continue
        who = record["rater_id"]
        for q in cols:
            value = record[q]
            if not who or who in values[item][q] or value not in tuple(map(str, range(1, 8))):
                invalid[item].add(q)
            else:
                values[item][q][who] = int(value)
    questions = {}
    for q in cols:
        means = {}
        state = Counter()
        for item in rows:
            scores = values[item][q]
            status = "invalid" if q in invalid[item] else "insufficient" if len(scores) < 3 else "eligible"
            state[status] += 1
            if status == "eligible":
                means[item] = Fraction(sum(scores.values()), len(scores))
                if q == "overall" and means[item] != rows[item]["overall"]:
                    raise ValueError("Previously projected overall mean changed")
        if q == "overall" and len(means) != 105:
            raise ValueError("Prior overall eligibility differs")
        partitions = {}
        for scope in ("all", "same_generator"):
            tally = {name: Counter() for name in ("cwr", "direct", "lpi", "words")}
            ties, strict = 0, 0
            for a, b in combinations(means, 2):
                if scope == "same_generator" and rows[a]["generator"] != rows[b]["generator"]:
                    continue
                target = sign(means[a], means[b])
                if not target:
                    ties += 1; continue
                strict += 1
                for k, name in enumerate(tally):
                    result = target * sign(rows[a]["methods"][k], rows[b]["methods"][k])
                    tally[name][{1: "agree", 0: "tie", -1: "oppose"}[result]] += 1
            methods = {}
            for name, c in tally.items():
                methods[name] = {key: c[key] for key in ("agree", "tie", "oppose")}
                methods[name]["credit"] = float(Fraction(2*c["agree"] + c["tie"], 2*strict)) if strict else None
            partitions[scope] = {"strict_pairs": strict, "reference_ties": ties, "methods": methods}
        questions[q] = {"states": dict(state), "eligible": len(means), "partitions": partitions}
    expected_raw = (PREVIOUS.parent / "aggregate.json").read_bytes()
    if digest(expected_raw) != "e2db9b862579e39eff4b2f111ce58c633c38285d3390de6e09e95facab2aa3e3":
        raise ValueError("Published aggregate changed")
    expected = json.loads(expected_raw)
    # Reconcile both scope partitions, including each method's complete counts.
    for scope, prior in (("all", "pooled"), ("same_generator", "same_generator")):
        if questions["overall"]["partitions"][scope] != expected["partitions"][prior]:
            raise ValueError("Published overall partition differs")
    output = {"population": 105, "questions": questions, "plan_sha256": PLAN_SHA,
              "previous_analyzer_sha256": PREVIOUS_SHA, "rating_member_sha256": digest(raw),
              "limitations": "Exploratory, selected shared-expert source; higher burden means more preparation, not higher quality."}
    encoded = (json.dumps(output, sort_keys=True, indent=2) + "\n").encode()
    with DEST.open("xb") as f:
        f.write(encoded)
    print(json.dumps(output, sort_keys=True))

if __name__ == "__main__":
    main()
