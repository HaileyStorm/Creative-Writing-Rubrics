"""Compare frozen direct vividness and word count against saved reader means."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
import sys


PINS = {
    "predictions-v1.private.json": "939f59370272f692ab37552877f92d1576d2d6e86cd432c7b62c2bb93d690d69",
    "reader-means-v1.private.json": "ff552f4492165b0245a2725c1d2c8b904761b93a68fbd44e6e7ac3ede626df45",
    "aggregate-v1.json": "d9f2c5c88407972c6e6fcc8503f62a2557e8be0338e3fe2925d9a75a3861b1ff",
}


def load(root, name):
    raw = (root / name).read_bytes()
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError("Saved input changed: " + name)
    return json.loads(raw)


def sign(x):
    return (x > 0) - (x < 0)


def percentile(values, n, d):
    x = Fraction(len(values) - 1) * Fraction(n, d)
    i = int(x)
    return float(values[i] * (1 - (x-i)) + values[min(i+1, len(values)-1)] * (x-i))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study_root", type=Path, help="Private original study directory")
    root = parser.parse_args().study_root
    p, refs, prior = (load(root, name) for name in PINS)
    if refs["predictions_sha256"] != PINS["predictions-v1.private.json"]:
        raise ValueError("Reference does not bind prediction freeze")
    identity = ("case_id", "ordinal", "item_id", "type", "block", "story_sha256")
    rows = []
    for a, b in zip(p["rows"], refs["case_means"], strict=True):
        if any(a[k] != b[k] for k in identity):
            raise ValueError("Poem identity mismatch")
        mean = b["panels"]["all_behavioral"]["mean_exact"]
        if a["direct"]["score"] is not None and a["words"] is not None and mean is not None:
            rows.append((Fraction(str(a["direct"]["score"])), int(a["words"]), Fraction(mean)))
    if len(rows) != 27:
        raise ValueError("Unexpected matched coverage")
    strict, totals = [], Counter()
    for i, j in combinations(range(len(rows)), 2):
        a, b = rows[i], rows[j]
        target = sign(a[2] - b[2])
        if not target:
            totals["reader_ties"] += 1
            continue
        d, w = sign(a[0] - b[0]), sign(a[1] - b[1])
        cd, cw = 1 + target*d, 1 + target*w
        strict.append((i, j, cd-cw))
        if d == w == 0:
            totals["both_tie"] += 1
        elif d == 0:
            totals["direct_tie_only"] += 1
        elif w == 0:
            totals["words_tie_only"] += 1
        elif d == w:
            totals["same_order"] += 1
            totals["same_order_agree" if d == target else "same_order_reverse"] += 1
        else:
            totals["opposite_order"] += 1
            totals["opposite_direct_agree" if d == target else "opposite_words_agree"] += 1
    common = prior["panels"]["all_behavioral"]["common_pairs"]
    delta = Fraction(sum(x[2] for x in strict), 2 * len(strict))
    expected = Fraction(2*common["methods"]["direct"]["agree"] + common["methods"]["direct"]["ties"]
                        - 2*common["methods"]["words"]["agree"] - common["methods"]["words"]["ties"],
                        2*common["strict_reader_pairs"])
    if len(strict) != common["strict_reader_pairs"] or delta != expected:
        raise ValueError("Original matched comparison differs")
    rng, draws = Random(20261216), []
    for _ in range(4000):
        counts = Counter(rng.randrange(len(rows)) for _ in rows)
        denominator = sum(counts[i]*counts[j] for i,j,_ in strict)
        if denominator:
            draws.append(Fraction(sum(counts[i]*counts[j]*v for i,j,v in strict), 2*denominator))
    draws.sort()
    result = {
        "policy": "poetry_sensory_direct_length_posthoc_v1",
        "source_sha256": PINS,
        "matched_poems": len(rows),
        "strict_reader_pairs": len(strict),
        "direct_minus_words_credit": float(delta),
        "prediction_direction_partition": dict(totals),
        "paired_poem_bootstrap": {
            "seed": 20261216, "draws": 4000, "valid_draws": len(draws),
            "interval_95": [percentile(draws, 1, 40), percentile(draws, 39, 40)],
            "conditioning": "Observed poems and reader means; readers not resampled; repeated copies of the same poem do not form pairs.",
        },
        "limits": "Post-hoc same-source development comparison; dependent pairs and shared readers. Word count is a baseline, not a literary-quality measure.",
    }
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n").encode())


if __name__ == "__main__":
    main()
