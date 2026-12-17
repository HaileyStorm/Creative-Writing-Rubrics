"""Classify private human files without publishing people or selected pairs."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import event_schema_audit as event_schema
from gpt_comparator_audit import integer

ROOT = Path(__file__).parent
MANIFEST = "9138cbe959bbd057ebf89e4a1bb5aab6a19213dd711ebd0cfa92e4d58c8c7897"
N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def extract(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Reference hash mismatch")
    with ZipFile(BytesIO(raw)) as z:
        sheets = sorted(x for x in z.namelist() if x.startswith("xl/worksheets/sheet") and x.endswith(".xml"))
        if len(sheets) != 1:
            raise ValueError("Unexpected worksheet count")
        ss = ET.fromstring(z.read("xl/sharedStrings.xml")) if "xl/sharedStrings.xml" in z.namelist() else None
        strings = ["".join(t.text or "" for t in x.iter(N + "t")) for x in ss.findall(N + "si")] if ss is not None else []
        sheet = ET.fromstring(z.read(sheets[0]))
        rows = []
        for row in sheet.findall(".//" + N + "row"):
            vals = {}
            for c in row.findall(N + "c"):
                col = "".join(x for x in c.get("r", "") if x.isalpha())
                if col not in ("A", "B"):
                    continue
                val = c.find(N + "v")
                inline = c.find(N + "is")
                if val is not None and val.text is not None:
                    vals[col] = strings[int(val.text)] if c.get("t") == "s" else val.text
                elif inline is not None:
                    vals[col] = "".join(t.text or "" for t in inline.iter(N + "t"))
            rows.append(vals)
    if not rows or rows[0] != {"A": "cause_event", "B": "effect_event"}:
        raise ValueError("Unexpected reference header")
    return rows[1:]


def main():
    raw = (ROOT / "human-reference-manifest.private.json").read_bytes()
    if sha256(raw).hexdigest() != MANIFEST:
        raise ValueError("Manifest hash mismatch")
    records = json.loads(raw)["files"]
    domains = {}
    for story, (name, pin) in event_schema.PINS.items():
        rows = event_schema.load_rows(ROOT / name, pin)
        domains[story] = ({integer(x["A"]) for x in rows}, {integer(x["B"]) for x in rows})
    out = {s: Counter() for s in domains}
    for item in records:
        story = item["name"].split("_")[1]
        if story not in domains:
            raise ValueError("Unexpected path")
        local, global_ids = domains[story]
        rows = extract(ROOT / "human-reference-private" / item["name"], item["sha256"])
        counts = Counter(); pairs = []
        for row in rows:
            a_raw, b_raw = row.get("A"), row.get("B")
            if (a_raw is None or not str(a_raw).strip()) and (b_raw is None or not str(b_raw).strip()):
                continue
            a, b = integer(a_raw), integer(b_raw)
            if a is None or b is None:
                counts["non_numeric_or_incomplete"] += 1
                continue
            counts["numeric_rows"] += 1
            counts["outside_local_rows"] += a not in local or b not in local
            counts["outside_event_lab_rows"] += a not in global_ids or b not in global_ids
            counts["self_rows"] += a == b
            pairs.append((a, b))
        counts["duplicates"] = len(pairs) - len(set(pairs))
        group = out[story]
        group["files"] += 1
        for key, value in counts.items():
            group[key] += value
        group["empty_files"] += not pairs
        group["files_with_invalid_or_unparsed"] += bool(counts["non_numeric_or_incomplete"] or counts["outside_local_rows"] or counts["self_rows"])
        group["files_compatible_both_numberings"] += bool(pairs) and not counts["outside_local_rows"] and not counts["outside_event_lab_rows"]
        group["files_local_only_among_numberings"] += bool(pairs) and not counts["outside_local_rows"] and bool(counts["outside_event_lab_rows"])
    result = {"protocol_sha256": sha256((ROOT / "COMPARATOR-PROTOCOL-v1.md").read_bytes()).hexdigest(),
              "reference_manifest_sha256": MANIFEST,
              "paths": {k: dict(v) for k, v in out.items()},
              "limits": ["Compatibility and human instructions do not prove actual numbering or completeness.",
                         "Counts report files, not verified unique people.", "No individual pairs, people, reasons, or text are output."]}
    encoded = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    with (ROOT / "human-schema-audit.json").open("xb") as f:
        f.write(encoded)
    print("sha256", sha256(encoded).hexdigest())
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
