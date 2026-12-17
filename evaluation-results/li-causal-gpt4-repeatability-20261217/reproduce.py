"""Reproduce the aggregate overlap of saved public causal-rating trials."""
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from statistics import median
from io import BytesIO
from xml.etree import ElementTree as ET
from zipfile import ZipFile

PINS = {
    "4003": ("sub3_4003_events.xlsx", "6ed76d9fe89b8448aa0ee544964ab880a12335b2c7351c739f72e6d22cbc8194"),
    "4004": ("sub4_4004_events.xlsx", "a2e347155ebb56e7c469cb602f5d73b4fce8bae63e5278c951ada16211b09b63"),
    "4014": ("sub14_4014_events.xlsx", "6a9acba6134470dc6c86419d42c900970c299c0cd31f38807ed2d93f20f85d4f"),
}

N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

def load_rows(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Input hash changed")
    with ZipFile(BytesIO(raw)) as z:
        shared = ET.fromstring(z.read("xl/sharedStrings.xml"))
        strings = ["".join(t.text or "" for t in item.iter(N + "t")) for item in shared.findall(N + "si")]
        root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        rows = []
        for row in root.findall(".//" + N + "row"):
            values = {}
            for cell in row.findall(N + "c"):
                column = "".join(x for x in cell.get("r", "") if x.isalpha())
                value = cell.find(N + "v")
                if value is None:
                    continue
                values[column] = strings[int(value.text)] if cell.get("t") == "s" else value.text
            rows.append(values)
    expected = {"A": "event", "B": "event_lab", "C": "scenes", "D": "story_texts"}
    if not rows or rows[0] != expected:
        raise ValueError("Unexpected header")
    return rows[1:]

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

def integer(value):
    try:
        d = Decimal(str(value).strip())
        return int(d) if d.is_finite() and d == d.to_integral_value() else None
    except (InvalidOperation, ValueError, TypeError):
        return None

def rows_from(path):
    with ZipFile(path) as z:
        ss = ET.fromstring(z.read("xl/sharedStrings.xml"))
        strings = ["".join(t.text or "" for t in x.iter(NS + "t")) for x in ss.findall(NS + "si")]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        rows = []
        for row in sheet.findall(".//" + NS + "row"):
            cells = {}
            for cell in row.findall(NS + "c"):
                col = "".join(x for x in cell.get("r", "") if x.isalpha())
                if col not in "ABC":
                    continue
                value = cell.find(NS + "v")
                if value is not None:
                    cells[col] = strings[int(value.text)] if cell.get("t") == "s" else value.text
            rows.append(cells)
    if not rows or rows[0] != {"A": "event_A_number", "B": "event_B_number", "C": "rating"}:
        raise ValueError("Unexpected comparator header")
    return rows[1:]

MANIFEST = "20eff9ac6cfcb725a14f93064240691da602fd657276d57a8152a70a892cde1c"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.manifest.read_bytes()
    if sha256(raw).hexdigest() != MANIFEST:
        raise ValueError("Changed manifest")
    groups = {k: [] for k in PINS}
    for item in json.loads(raw)["files"]:
        match = re.fullmatch(r"gpt-4_ptv5_stv(4003|4004|4014)_trial([1-5])\.xlsx", item["name"])
        if not match:
            raise ValueError("Unexpected trial")
        story = match.group(1)
        path = args.inputs / "gpt4-comparator" / item["name"]
        if sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("Changed file")
        events = load_rows(args.inputs / PINS[story][0], PINS[story][1])
        valid = {integer(r["A"]) for r in events}
        pairs = []
        for row in rows_from(path):
            a, b, rating = (integer(row.get(x)) for x in "ABC")
            if a not in valid or b not in valid or a >= b or rating is None or not 5 <= rating <= 10:
                raise ValueError("Unexpected comparator row")
            pairs.append((a, b))
        if len(pairs) != len(set(pairs)):
            raise ValueError("Duplicate pair")
        groups[story].append(set(pairs))
    out = {}
    for story, trials in groups.items():
        if len(trials) != 5:
            raise ValueError("Unexpected number of trials")
        pair_counts = Counter(pair for trial in trials for pair in trial)
        jaccard = [len(a & b) / len(a | b) for a, b in combinations(trials, 2) if a | b]
        out[story] = {
            "listed_counts": [len(x) for x in trials],
            "union_pairs": len(pair_counts),
            "pairs_in_all_five": sum(n == 5 for n in pair_counts.values()),
            "pairs_in_only_one": sum(n == 1 for n in pair_counts.values()),
            "pairwise_jaccard_min_median_max": [min(jaccard), median(jaccard), max(jaccard)],
        }
    result = {"source_manifest_sha256": MANIFEST, "paths": out,
              "limits": ["Saved files, not independently authenticated calls; within-path only.",
                         "Jaccard treats unlisted pairs as unselected, not proven negatives.",
                         "No human ratings or model-to-human agreement were used."]}
    encoded = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    with args.output.open("xb") as f:
        f.write(encoded)
    print("sha256", sha256(encoded).hexdigest())
    print(json.dumps(result, sort_keys=True))

if __name__ == "__main__":
    main()
