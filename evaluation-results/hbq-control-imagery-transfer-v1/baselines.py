"""Commit to control predictions without reading any trial responses."""
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import sys

from inventory import inventory, load


def predictions(root, norms):
    cases = inventory(root)
    raw = norms.read_bytes()
    if sha256(raw).hexdigest() != "445d363fb1f9f3e50b86d88e2f46cdc9a22b5dd8a713ce4e7be2a773d57f43c5":
        raise ValueError("norms changed")
    lexicon = {row["Word"].casefold(): Fraction(row["Minkowski3.perceptual"])
               for row in csv.DictReader(raw.decode("utf-8-sig").splitlines())}
    items = load(root, "items-private.json",
                 "467a96709dfe8534847b7c7ff6e7487d82d269f1eb7e6f4ea672ad6975d343ae")
    results = {}
    for item in items:
        key = item["item_id"]
        if key not in cases:
            continue
        raw = (root / item["input_path"]).read_bytes()
        if sha256(raw).hexdigest() != item["pdf_text_sha256_utf8"]:
            raise ValueError("source changed")
        words = re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", raw.decode())
        tokens = [w.replace("’", "'").casefold() for w in words]
        known = [lexicon[t] for t in tokens if t in lexicon]
        results[key] = (cases[key][1], len(tokens), len(known),
                        sum(known) / len(known) if known else None)
    return results


if __name__ == "__main__":
    results = predictions(*map(Path, sys.argv[1:]))
    payload = json.dumps(results, sort_keys=True, separators=(",", ":"), default=str)
    print("prediction commitment", sha256(payload.encode()).hexdigest())
    print("known/total", sum(x[2] for x in results.values()), sum(x[1] for x in results.values()))
    print("available", sum(x[3] is not None for x in results.values()))
    totals = Counter()
    for (a, _, _, x), (b, _, _, y) in combinations(results.values(), 2):
        if x is None or y is None:
            totals["missing"] += 1
        elif x == y:
            totals["perceptual tie"] += 1
        elif a == b:
            totals["length tie"] += 1
        elif (x > y) == (a > b):
            totals["agree"] += 1
        else:
            totals["oppose"] += 1
    print(totals)
