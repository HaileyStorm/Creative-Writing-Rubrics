"""Compare a previously frozen image-domain development projection."""
import hashlib
import itertools
import json
import argparse
from pathlib import Path

PINS = {"projection": "e9f85fcd0d097b48f51a3cb54ee96c4fe80c1846304215aa3d6faee9cef04f51",
        "reference": "ce117e339afa86aeadf62db17c673119a5e1406012b17f076a27121ab07f40c4"}


def load(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("input hash mismatch")
    return json.loads(raw)


def direction(a, b):
    return (a > b) - (a < b)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projection", type=Path, help="Frozen private image-domain projection")
    parser.add_argument("reference", type=Path, help="Previously selected private reference projection")
    parser.add_argument("output", type=Path, help="New aggregate output file")
    args = parser.parse_args()
    projections = load(args.projection, PINS["projection"])["cases"]
    refs = load(args.reference, PINS["reference"])["cases"]
    if len(projections) != 12 or len(refs) != 12:
        raise ValueError("unexpected case count")
    for p, r in zip(projections, refs):
        if any(p[k] != r[k] for k in ("text_sha256", "field_sha256", "tsv_line_1_based", "source_condition")):
            raise ValueError("reference and prediction identities differ")
    eligible = [i for i, p in enumerate(projections) if p["eligible"]]
    pairs = list(itertools.combinations(eligible, 2))
    out = {"policy": "image_domain_retrospective_comparison_v1", "input_hashes": PINS,
           "all_cases": 12, "eligible_cases": len(eligible), "planned_pairs": 66,
           "eligible_pairs": len(pairs), "axes": {},
           "limitations": ["Post-hoc selection on an already exposed development cohort.",
               "Image and language are not the expert emotion/readability constructs.",
               "Pairwise comparisons share poems and a single expert; not independent confirmation.",
               "Domain-only score is not a full CWR score or eligible candidate promotion."]}
    for axis in ("emotion", "readability"):
        counts = {"reference_ties": 0, "strict_reference_pairs": 0,
                  "image_matches": 0, "image_opposes": 0, "image_ties": 0,
                  "direct_matches": 0, "direct_opposes": 0, "direct_ties": 0,
                  "direct_unavailable": 0}
        for i, j in pairs:
            h = direction(refs[i]["scores"][axis], refs[j]["scores"][axis])
            if not h:
                counts["reference_ties"] += 1
                continue
            counts["strict_reference_pairs"] += 1
            c = direction(projections[i]["image_observed"], projections[j]["image_observed"])
            counts["image_" + ("ties" if c == 0 else "matches" if c == h else "opposes")] += 1
            a, b = projections[i]["direct"][axis], projections[j]["direct"][axis]
            if a is None or b is None:
                counts["direct_unavailable"] += 1
            else:
                d = direction(a, b)
                counts["direct_" + ("ties" if d == 0 else "matches" if d == h else "opposes")] += 1
        out["axes"][axis] = counts
    raw = (json.dumps(out, sort_keys=True, indent=2) + "\n").encode()
    with args.output.open("xb") as f:
        f.write(raw)
    print(raw.decode(), end="")
    print("sha256", hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
