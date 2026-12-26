"""Reproduce the structural transfer inventory without loading participant data."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
import unicodedata


def load(root, name, pin):
    raw = (root / name).read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError(name)
    return json.loads(raw)


def inventory(root):
    manifest = load(root, "manifest.json", "6cf3c10c7f2823b54f2d8230b72808fa9a2fc09b9065027ad131561ed0653257")
    items = load(root, "items-private.json", "467a96709dfe8534847b7c7ff6e7487d82d269f1eb7e6f4ea672ad6975d343ae")
    seen = set()
    cases = {}
    for item in items:
        path = (root / item["input_path"]).resolve(strict=True)
        if not path.is_relative_to((root / "inputs").resolve(strict=True)):
            raise ValueError("source path")
        raw = path.read_bytes()
        digest = sha256(raw).hexdigest()
        if digest != manifest["artifacts"][item["input_path"]]["sha256"]:
            raise ValueError("source mismatch")
        norm = " ".join(unicodedata.normalize("NFKC", raw.decode()).casefold().split())
        if norm in seen:
            raise ValueError("duplicate text")
        seen.add(norm)
        rule = item["source_identity_rule"]
        if (item["PoemType"] != "C" or item["item_id"] == "on006648-v1-C001"
                or not item["source_correspondence_one_to_one"]
                or rule["kind"] != "LINE_BOUNDARY_ASCII_WHITESPACE_FULLTEXT"
                or rule["source_difference_review"] is not None):
            continue
        requests = [r for r in manifest["requests"] if r["artifact_id"] == item["artifact_id"]]
        if not requests or any(r["source_text_sha256"] != digest for r in requests):
            raise ValueError("bad request join")
        cases[item["item_id"]] = (item["block"], len(raw.decode().split()), len(requests))
    return cases


if __name__ == "__main__":
    cases = inventory(Path(sys.argv[1]))
    pairs = Counter((a[0] == b[0], a[1] == b[1]) for a, b in combinations(cases.values(), 2))
    print("cases", len(cases), "blocks", Counter(v[0] for v in cases.values()))
    print("words", Counter(v[1] for v in cases.values()))
    print("planned rows per case", Counter(v[2] for v in cases.values()))
    print("(same block, same words)", pairs)
    print("membership", sha256("\n".join(sorted(cases)).encode()).hexdigest())
