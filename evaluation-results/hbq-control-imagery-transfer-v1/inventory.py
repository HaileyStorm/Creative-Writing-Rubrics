"""Check stimulus and trial identities without reading responses."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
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


def audit_trials(root, cases, acquisition):
    """Use identity-only projection 226; do not infer rating availability."""
    data = load(root, "identity-reconciliation-private.json",
                "d8706e96424f3a14fc7ac29773c1870f00e762c6e7885c359971bf245dcb4016")
    readers = {}
    for row in data["rows"]:
        readers.setdefault(row["participant_file_id"], []).append(row)
    if len(readers) != 51:
        raise ValueError("reader inventory")
    acquired = load(acquisition, "acquired.json",
                    "d09a73fc2993937a33887bb2c3993439676320bf6123706f5fc6fbbac494564f")
    hashes = {r["participant_id"]: r["content"]["sha256"] for r in acquired["records"]}
    if hashes.keys() != readers.keys() or len(acquired["records"]) != 51:
        raise ValueError("acquisition inventory")
    panels = {key: set() for key in cases}
    disposition, controls = Counter(), Counter()
    for participant, rows in readers.items():
        if {r["source_payload_sha256"] for r in rows} != {hashes[participant]}:
            raise ValueError("participant file version")
        rows.sort(key=lambda r: r["source_projection_record"])
        if [r["source_projection_record"] for r in rows] != list(range(1, 211)):
            raise ValueError("trial sequence")
        markers = [r["literal_csv_Block"] for r in rows[::30]]
        seen = set()
        for j, row in enumerate(rows):
            if j % 30 and row["literal_csv_Block"]:
                raise ValueError("unexpected marker")
            if row["PoemType"] != "C":
                continue
            key = row["item_id"]
            if row["status"] != "UNIQUE" or row["firstline_fallback_attempted"] or key in seen:
                raise ValueError("ambiguous control")
            seen.add(key)
            controls[row["join_route"]] += 1
            if key not in cases:
                continue
            block = cases[key][0]
            if row["source_derived_Block"] != block:
                raise ValueError("source assignment changed")
            marker = markers[j // 30]
            if marker not in {f"Block-{b}" for b in range(1, 8)} or markers.count(marker) != 1:
                disposition["invalid or repeated marker"] += 1
            elif marker != f"Block-{block}":
                disposition["different block"] += 1
            else:
                disposition["consistent"] += 1
                panels[key].add(participant)
        if len(seen) != 70 or not cases.keys() <= seen:
            raise ValueError("incomplete control set")
    print("control routes", controls)
    print("selected slots", disposition)
    print("consistent slots per text", Counter(map(len, panels.values())))
    pairs = [(panels[a], panels[b]) for a, b in combinations(cases, 2)
             if cases[a][1] == cases[b][1]]
    print("consistent on all texts", len(set.intersection(*panels.values())))
    print("equal-length pairs with different panels", sum(a != b for a, b in pairs))
    print("shared slots per equal-length pair", Counter(len(a & b) for a, b in pairs))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--trials", type=Path, nargs=2, metavar=("IDENTITY_ROOT", "ACQUISITION"))
    args = parser.parse_args()
    cases = inventory(args.root)
    if args.trials:
        audit_trials(args.trials[0], cases, args.trials[1])
    pairs = Counter((a[0] == b[0], a[1] == b[1]) for a, b in combinations(cases.values(), 2))
    print("cases", len(cases), "blocks", Counter(v[0] for v in cases.values()))
    print("words", Counter(v[1] for v in cases.values()))
    print("planned rows per case", Counter(v[2] for v in cases.values()))
    print("(same block, same words)", pairs)
    print("membership", sha256("\n".join(sorted(cases)).encode()).hexdigest())
