"""Post-hoc matched comparison across three already-opened Ludic cohorts.

Reads retained predictions and selected reference projections only.  Does not
open the source ratings member, send a request, or write individual results.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from itertools import combinations
from pathlib import Path
from random import Random
from zipfile import ZipFile
import json
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: analyze.py RESEARCH_ROOT OUTPUT_JSON")
ROOT = Path(sys.argv[1]).resolve()
FIRST = ROOT / "ludic-source-20261216"
SECOND = ROOT / "ludic-table-entry-suffix-20261216"
THIRD = ROOT / "ludic-reserve-study-20261217"
PINS = {
    "first_prediction": (FIRST / "predictions-freeze-v1.json", "365862f2e43124bb6c22cda39cc7e0a271f29017e69ca07f6d74fe84291f5c3f"),
    "first_reference": (FIRST / "reference-projection-v1.json", "b1cb0785617f1b42692f616f4c60f4a6932751b7f75557e13b5a5b487595cf82"),
    "first_aggregate": (FIRST / "aggregate-v1.json", "d4b0c6b776498f0d12c97f03afc10b7947753469eb404a5f2b7a19991947848d"),
    "source": (FIRST / "ludicmetrics_dataset_v1.1.0.zip", "8a6eb34c0b27d892257e9fb3003c770d342c44deeefa6b1f16faac92fe8829e0"),
    "second_prediction": (SECOND / "combined-predictions-v1.private.json", "f4c5026fb0bbafe1aaf42c2bf439290fca371772778acf41c887357b0b13b542"),
    "second_reference": (SECOND / "reference-q4-v1.private.json", "86add619397fcd45b490afa0e46305d3ba0335bfdb746f4e1cf0afc271c5c709"),
    "second_aggregate": (SECOND / "aggregate-v1.json", "3259df10baecc18ae1a8808275b75a11d4dd11d1cdd476905fdb5e39bb05480a"),
    "third_prediction": (THIRD / "predictions-freeze-v1.json", "4f304c9f1bb8dc409a355639d178de5bf53c62482efb03274a7fe8e01fe2f434"),
    "third_lpi": (THIRD / "lpi-freeze-v1.json", "4641421e4e9956c0e0491808b8eb0bc33b0212b395e129325736c599cc11c838"),
    "third_reference": (THIRD / "reference-projection-v1.json", "71f6fa69fde4a66cefe0a28608afd1901285226518b9f590de1139ac0e60d330"),
    "third_aggregate": (THIRD / "aggregate-v1.json", "87074f44ab3ecf27f6899c7e42e38765051a35a612d7f9f51efccfd0ea484e77"),
}
METHODS = ("cwr", "direct", "lpi", "words")
SEED, DRAWS = 20261217, 2000


def get(name):
    path, expected = PINS[name]
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError("Input hash differs: " + name)
    return data


def index(items):
    result = {x["item_id"]: x for x in items}
    if len(result) != len(items):
        raise ValueError("Repeated item ID")
    return result


def rat(x):
    return Fraction(str(x)) if x is not None else None


def sgn(a, b):
    return (a > b) - (a < b)


def main():
    p1, r1, a1 = (json.loads(get(name)) for name in ("first_prediction", "first_reference", "first_aggregate"))
    p2, r2, a2 = (json.loads(get(name)) for name in ("second_prediction", "second_reference", "second_aggregate"))
    p3, l3, r3, a3 = (json.loads(get(name)) for name in ("third_prediction", "third_lpi", "third_reference", "third_aggregate"))
    if (l3["freeze_sha256"] != PINS["third_prediction"][1] or r3["freeze_sha256"] != PINS["third_prediction"][1]
            or r3["lpi_sha256"] != PINS["third_lpi"][1] or a3["reference_sha256"] != PINS["third_reference"][1]):
        raise ValueError("Third study bindings differ")
    if (r1["freeze_sha256"] != PINS["first_prediction"][1]
            or a1["reference_sha256"] != PINS["first_reference"][1]
            or r2["combined_sha256"] != PINS["second_prediction"][1]
            or a2["reference_sha256"] != PINS["second_reference"][1]):
        raise ValueError("Retained study binding differs")
    first, first_refs = index(p1["cases"]), index(r1["cases"])
    second, second_refs, lpi2 = index(p2["rows"]), index(r2["rows"]), index(p2["source_lpi"])
    third, third_refs, lpi3 = index(p3["cases"]), index(r3["cases"]), index(l3["cases"])
    if len(third) != 48 or set(third) != set(third_refs) or set(third) != set(lpi3):
        raise ValueError("Third membership differs")
    if (set(first) | set(second)) & set(third):
        raise ValueError("Third selection overlaps earlier IDs")
    if len(first) != 36 or len(second) != 36 or set(first) & set(second):
        raise ValueError("Study selections overlap or membership changed")
    hashes1 = {row["story_sha256"] for row in first.values()}
    hashes2 = {row["story_sha256"] for row in second.values()}
    hashes3 = {row["story_sha256"] for row in third.values()}
    if len(hashes3) != 48 or hashes3 & (hashes1 | hashes2):
        raise ValueError("Third story hashes overlap")
    if len(hashes1) != 36 or len(hashes2) != 36 or hashes1 & hashes2:
        raise ValueError("Selected exact story hashes overlap")
    if set(first) != set(first_refs) or set(second) != set(lpi2) or not set(second_refs) <= set(second):
        raise ValueError("Predictions and reference memberships differ")
    with ZipFile(BytesIO(get("source"))) as archive:
        names = [x for x in archive.namelist() if x.endswith("/data/backstories_human_rated.jsonl")]
        if len(names) != 1:
            raise ValueError("Source metadata member differs")
        # No source numbers are interpreted and the human-rating member is not read.
        metadata = index([{k: x[k] for k in ("item_id", "generator", "cell_id")}
                          for line in archive.read(names[0]).splitlines() if line.strip()
                          for x in [json.loads(line, parse_int=lambda _: None, parse_float=lambda _: None)]])
    if len(metadata) != 120 or not (set(first) | set(second) | set(third)) <= set(metadata):
        raise ValueError("Source membership differs")
    rows = []
    for item, p in first.items():
        r = first_refs[item]
        if r["reference_state"] != "eligible":
            continue
        fields = (r["overall_mean_fraction"], p["canonical"], p["direct"], r["author_lpi"], p["word_count"])
        if any(x is None for x in fields):
            continue
        rows.append(("first", metadata[item]["generator"], metadata[item]["cell_id"], tuple(map(rat, fields))))
    for item, p in second.items():
        r = second_refs.get(item)
        if r is None or r["reference_state"] != "eligible":
            continue
        metric = lpi2[item]
        if (metadata[item]["generator"], metadata[item]["cell_id"]) != (metric["generator"], metric["cell"]):
            raise ValueError("Generator or cell identity differs")
        fields = (r["overall_mean_fraction"], p["cwr"]["score"], p["direct"]["score"], metric["author_lpi"], p["words"])
        if any(x is None for x in fields):
            continue
        rows.append(("second", metric["generator"], metric["cell"], tuple(map(rat, fields))))
    for item, p in third.items():
        r, metric = third_refs[item], lpi3[item]
        if r["state"] != "eligible":
            continue
        if (metadata[item]["generator"], metadata[item]["cell_id"]) != (metric["generator"], metric["cell"]):
            raise ValueError("Third generator or cell differs")
        fields = (r["mean"], p["canonical"], p["direct"], metric["author_lpi"], p["word_count"])
        if any(x is None for x in fields) or r["rater_count"] < 3:
            raise ValueError("Third matched row incomplete")
        rows.append(("third", metric["generator"], metric["cell"], tuple(map(rat, fields))))
    if Counter(x[0] for x in rows) != {"first": 33, "second": 29, "third": 43}:
        raise ValueError("Matched study counts differ")
    groups = defaultdict(list)
    for i, (cohort, generator, cell, values) in enumerate(rows):
        if not isinstance(generator, str) or not generator or not isinstance(cell, str) or not cell:
            raise ValueError("Missing group label")
        if not (1 <= values[0] <= 7 and 0 <= values[1] <= 100 and 1 <= values[2] <= 7 and 0 <= values[3] <= 1 and values[4] > 0):
            raise ValueError("Unexpected score range")
        groups[(cohort, generator)].append(i)
    pairs = defaultdict(list)
    ties = Counter()
    for i, j in combinations(range(len(rows)), 2):
        a, b = rows[i], rows[j]
        strata = ["pooled", "same_generator" if a[1] == b[1] else "different_generator",
                  "within_cohort" if a[0] == b[0] else "across_cohorts"]
        if a[0] == b[0]:
            strata.append(a[0])
            strata.append(a[0] + ("_same_generator" if a[1] == b[1] else "_different_generator"))
        human = sgn(a[3][0], b[3][0])
        for key in strata:
            if not human:
                ties[key] += 1
            else:
                pairs[key].append((i, j, tuple(1 + human * sgn(x, y) for x, y in zip(a[3][1:], b[3][1:]))))
    result = {}
    for key in ("first", "second", "third", "first_same_generator", "second_same_generator", "third_same_generator", "first_different_generator", "second_different_generator", "third_different_generator", "pooled", "same_generator", "different_generator", "within_cohort", "across_cohorts"):
        n = len(pairs[key])
        table = {}
        for k, name in enumerate(METHODS):
            c = Counter(row[2][k] for row in pairs[key])
            table[name] = {"agree": c[2], "tie": c[1], "oppose": c[0],
                           "credit": float(Fraction(2*c[2]+c[1], 2*n)) if n else None}
        result[key] = {"strict_pairs": n, "reference_ties": ties[key], "methods": table}
    for name, old in (("cwr", "canonical"), ("direct", "direct"), ("lpi", "lpi"), ("words", "word_count")):
        actual = result["first"]["methods"][name]
        expected = a1["methods"][old]
        if [actual[x] for x in ("agree", "tie", "oppose")] != [expected[x] for x in ("correct", "tie", "wrong")]:
            raise ValueError("First published partition does not reconcile")
    for name, old in (("cwr", "cwr"), ("direct", "direct"), ("lpi", "author_lpi"), ("words", "words")):
        actual, expected = result["second"]["methods"][name], a2["analysis"]["pair_ordering"]["pooled"]["methods"][old]
        if [actual[x] for x in ("agree", "tie", "oppose")] != [expected[x] for x in ("agree", "tie", "oppose")]:
            raise ValueError("Second published partition does not reconcile")
    for key, oldkey in (("third", "pooled"), ("third_same_generator", "same_generator"), ("third_different_generator", "different_generator")):
        actual, expected = result[key], a3["partitions"][oldkey]
        if (actual["strict_pairs"], actual["reference_ties"]) != (expected["strict_pairs"], expected["reference_ties"]):
            raise ValueError("Third pair denominators do not reconcile")
        for name in METHODS:
            if any(actual["methods"][name][x] != expected["methods"][name][x] for x in ("agree", "tie", "oppose")):
                raise ValueError("Third pair partition does not reconcile")
    rng, differences = Random(SEED), {"pooled": [], "same_generator": []}
    for _ in range(DRAWS):
        weights = Counter(i for indices in groups.values() for i in rng.choices(indices, k=len(indices)))
        for key, values in differences.items():
            denom = sum(weights[i]*weights[j] for i,j,_ in pairs[key])
            if denom:
                numerator = sum(weights[i]*weights[j]*(v[1]-v[0]) for i,j,v in pairs[key])
                values.append(float(Fraction(numerator, 2*denom)))
    intervals = {}
    for key, vals in differences.items():
        vals.sort()
        def quantile(q):
            x = (len(vals)-1)*q
            low = int(x)
            return vals[low] + (vals[min(low+1,len(vals)-1)]-vals[low])*(x-low)
        intervals[key] = {"valid_draws": len(vals), "interval": [quantile(.025), quantile(.975)] if vals else None}
    distributions = {}
    for label, selected in (("pooled", rows), ("first", [r for r in rows if r[0] == "first"]),
                            ("second", [r for r in rows if r[0] == "second"]), ("third", [r for r in rows if r[0] == "third"])):
        distributions[label] = {}
        for i, name, bounds in ((0, "reference", (1, 7)), (1, "cwr", (0, 100)),
                                (2, "direct", (1, 7)), (3, "lpi", (0, 1)), (4, "words", None)):
            values = [row[3][i] for row in selected]
            item = {"available": len(values), "distinct": len(set(values)),
                    "exact_floor": None, "near_floor": None, "exact_ceiling": None, "near_ceiling": None}
            if bounds:
                low, high = map(Fraction, bounds)
                margin = (high-low) / 10
                item.update(exact_floor=sum(v == low for v in values), near_floor=sum(v <= low+margin for v in values),
                            exact_ceiling=sum(v == high for v in values), near_ceiling=sum(v >= high-margin for v in values))
            distributions[label][name] = item
    output = {"policy": "ludic_three_cohort_matched_posthoc_v1", "source_hashes": {k:v[1] for k,v in PINS.items()},
              "analyzer_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "planned_cases": 120, "matched_cases": len(rows), "cohort_sizes": {"first":33,"second":29,"third":43},
              "partitions": result, "distributions": distributions, "bootstrap": {"seed":SEED,"draws":DRAWS,
                  "direct_minus_cwr":intervals,"unit":"story resampled within study and generator; experts not resampled"},
              "limitations": ["Post-hoc three cohorts from one source; repeated experts and prior exposure remain.",
                  "Cross-cohort pairs compare different judging runs; models and expert means are not independent.",
                  "Missing references and held candidate are not replaced; input and individual results remain private.",
                  "Author LPI is a supplied source score; direct and CWR target different constructs."]}
    encoded = (json.dumps(output, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
    destination = Path(sys.argv[2])
    with destination.open("xb") as f:
        f.write(encoded)
    print(json.dumps({"sha256":sha256(encoded).hexdigest(), "matched":len(rows), "partitions":result, "distributions":distributions,
                      "bootstrap":output["bootstrap"]}, sort_keys=True))


if __name__ == "__main__":
    main()
