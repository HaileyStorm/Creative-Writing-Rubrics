"""Count joint errors on the already opened Chiang cohesion development pairs."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import recount


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python error_overlap.py <private-study-directory>")
    recount.ROOT = Path(sys.argv[1])
    predictions = recount.load(recount.ROOT / "predictions-v1.private.json", recount.PREDICTION_SHA)
    references = recount.load(recount.ROOT / "references-v1.private.json", recount.REFERENCE_SHA)
    if references.get("prediction_sha256") != recount.PREDICTION_SHA:
        raise ValueError("Reference binding differs")
    refs = {(r["prompt_group_sha256"], r["story_sha256"]): r["cohesion_ratings"]
            for r in references["rows"]}
    if len(refs) != 48:
        raise ValueError("Unexpected reference identities")
    groups = defaultdict(list)
    for row in predictions["rows"]:
        key = (row["prompt_group_sha256"], row["story_sha256"])
        ratings = refs.pop(key)
        if ratings is None or len(ratings) != 3 or any(type(x) is not int or not 1 <= x <= 5 for x in ratings):
            raise ValueError("Unexpected reference ratings")
        groups[key[0]].append((sum(ratings), row["direct"], row["cwr"]["canonical"], row["words"]))
    if refs or len(groups) != 24 or any(len(rows) != 2 for rows in groups.values()):
        raise ValueError("Unexpected pairs")
    counts = Counter()
    for first, second in groups.values():
        human, direct, canonical, length = (recount.sign(first[i], second[i]) for i in range(4))
        if not human:
            counts["reference_ties"] += 1
            continue
        if not direct or not canonical:
            raise ValueError("Unexpected predicted tie on strict pair")
        counts[("direct_correct" if direct == human else "direct_wrong") + "_" +
               ("canonical_correct" if canonical == human else "canonical_wrong")] += 1
        counts["direct_canonical_disagree"] += direct != canonical
        counts["direct_length_disagree"] += direct != length
    if sum(v for k, v in counts.items() if k.startswith("direct_correct_") or k.startswith("direct_wrong_")) != 20:
        raise ValueError("Strict pair denominator differs")
    print(json.dumps(dict(sorted(counts.items())), sort_keys=True))


if __name__ == "__main__":
    main()
