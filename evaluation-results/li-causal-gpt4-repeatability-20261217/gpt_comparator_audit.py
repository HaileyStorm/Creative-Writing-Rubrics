"""Summarize saved GPT-4 pair files, without reading human reference ratings."""
from collections import Counter
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import event_schema_audit as schema

ROOT = Path(__file__).parent
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
MANIFEST_SHA = "20eff9ac6cfcb725a14f93064240691da602fd657276d57a8152a70a892cde1c"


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


def main():
    manifest_bytes = (ROOT / "gpt4-comparator-manifest.json").read_bytes()
    if sha256(manifest_bytes).hexdigest() != MANIFEST_SHA:
        raise ValueError("Manifest changed")
    files = json.loads(manifest_bytes)["files"]
    if len(files) != 15:
        raise ValueError("Unexpected count")
    domains = {}
    for story, (name, pin) in schema.PINS.items():
        rows = schema.load_rows(ROOT / name, pin)
        domains[story] = ({integer(r["A"]) for r in rows}, {integer(r["B"]) for r in rows})
    summary = {}
    for file in files:
        match = re.fullmatch(r"gpt-4_ptv5_stv(4003|4004|4014)_trial([1-5])\.xlsx", file["name"])
        if not match:
            raise ValueError("Unexpected filename")
        story, trial = match.groups()
        path = ROOT / "gpt4-comparator" / file["name"]
        if sha256(path.read_bytes()).hexdigest() != file["sha256"]:
            raise ValueError("Comparator changed")
        rows = rows_from(path)
        local, global_ids = domains[story]
        cnt = Counter(); ratings = Counter(); pairs = []
        for row in rows:
            a, b, rating = integer(row.get("A")), integer(row.get("B")), integer(row.get("C"))
            if a is None or b is None:
                cnt["unparsed_pair"] += 1
                continue
            cnt["parsed_pair"] += 1
            cnt["both_local"] += a in local and b in local
            cnt["both_event_lab"] += a in global_ids and b in global_ids
            cnt["self_pair"] += a == b
            cnt["ascending"] += a < b
            cnt["descending"] += a > b
            pairs.append((a, b))
            ratings[str(rating) if rating is not None else "noninteger_or_missing"] += 1
        cnt["duplicate_directed_rows"] = len(pairs) - len(set(pairs))
        summary[f"{story}_trial{trial}"] = {"rows": len(rows), "pair_checks": dict(cnt), "ratings": dict(ratings)}
    result = {"source_manifest_sha256": MANIFEST_SHA, "trials": summary,
              "limits": ["Range/set compatibility is not proof of actual identifier meaning or mapping.",
                         "Counts describe saved files, not independently authenticated model calls or completeness.",
                         "No human ratings were opened; no model or human agreement is evaluated."]}
    raw = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    with (ROOT / "gpt4-comparator-audit.json").open("xb") as f:
        f.write(raw)
    print("sha256", sha256(raw).hexdigest())
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
