"""Summarize the input workbooks' columns without emitting narrative text."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from statistics import median
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).parent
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


def main():
    summary, text_hashes = {}, {}
    for story, (name, pin) in PINS.items():
        rows = load_rows(ROOT / name, pin)
        fields = {}
        for col in "ABCD":
            values = [str(row[col]).strip() for row in rows if col in row and str(row[col]).strip()]
            lengths = [len(s) for s in values]
            fields[col] = {"nonempty": len(values), "unique": len(set(values)),
                           "numeric": sum(v.isdigit() for v in values),
                           "median_chars": median(lengths) if lengths else None}
            if col == "D":
                text_hashes[story] = {sha256(" ".join(v.split()).encode()).hexdigest() for v in values}
        summary[story] = {"data_rows": len(rows), "columns": fields}
    overlaps = {}
    for a, b in (("4003", "4004"), ("4003", "4014"), ("4004", "4014")):
        overlaps[a + "_" + b] = len(text_hashes[a] & text_hashes[b])
    out = {"headers": ["event", "event_lab", "scenes", "story_texts"],
           "paths": summary, "normalized_D_exact_overlap_counts": overlaps,
           "limits": ["Input-only column summaries do not establish event alignment, presentation, rights or label joins.",
                      "Exact normalized text overlap is not semantic independence.",
                      "No human/GPT reference workbooks or individual narrative texts were output."]}
    encoded = (json.dumps(out, indent=2, sort_keys=True) + "\n").encode()
    with (ROOT / "event-schema-audit.json").open("xb") as f:
        f.write(encoded)
    print("sha256", sha256(encoded).hexdigest())
    print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    main()
