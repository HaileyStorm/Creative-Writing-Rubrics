"""Build a label-free context study from the pinned PLOS supplement."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

PIN = "dbf2d779888bc883c43404fddba4df7247723b1cff48a995cbbbc3f06279ea8a"


def digest(obj):
    return sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode()).hexdigest()


def tokens(text):
    return re.findall(r"[^\W\d_]+", text.casefold())


def sheets(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Unexpected workbook")
    with ZipFile(BytesIO(raw)) as book:
        strings = ["".join(s.itertext()) for s in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        for n in (1, 2):
            root = ET.fromstring(book.read(f"xl/worksheets/sheet{n}.xml"))
            yield strings, root.findall(".//{*}row")


def text_rows(sheet, fields, skip):
    strings, rows = sheet
    out = {}
    for row in rows[skip:]:
        record = {}
        for cell in row:
            col = cell.get("r").rstrip("0123456789")
            if col in fields and cell.get("t") == "s":
                record[col] = strings[int(cell.findtext("{*}v"))]
        if not record:
            continue
        if set(record) != set(fields) or record["A"] in out:
            raise ValueError("Ambiguous text row")
        out[record["A"]] = record
    return out


def prepare(path):
    s1, s2 = sheets(path)
    info = text_rows(s1, "ACD", 3)
    contexts = text_rows(s2, "ABCDE", 2)
    if (len(info), len(contexts)) != (115, 65):
        raise ValueError("Unexpected table sizes")
    authors = sorted({r["E"] for r in contexts.values()},
                     key=lambda a: sha256(("CWR-it-v1:" + a).encode()).digest())
    rows = []
    for target, r in contexts.items():
        source = info[target]
        if source["D"] != r["E"] or not (r["D"] == source["C"] or r["D"].startswith(source["C"] + "- ")):
            raise ValueError("Source mismatch")
        phrase, body = tokens(target), tokens(r["C"])
        starts = [i for i in range(len(body)) if body[i:i+len(phrase)] == phrase]
        if len(phrase) != 3 or len(starts) != 1:
            raise ValueError("Ambiguous target")
        i = starts[0]
        rest = tokens(r["B"]) + body[:i] + body[i+3:]
        rows.append(dict(target=target, introduction=r["B"], passage=r["C"], author=r["E"],
                         extended_title=source["C"] != r["D"], reserve=r["E"] in authors[:5],
                         length=len(rest), brevity=-sum(map(len, rest))/len(rest),
                         recurrence=rest.count(phrase[0])+rest.count(phrase[-1])))
    return rows


def manifest(rows):
    result = {"workbook_sha256": PIN, "extended_titles": sum(r["extended_title"] for r in rows)}
    for reserve, label in [(False, "development"), (True, "reserve")]:
        panel = [r for r in rows if r["reserve"] == reserve]
        result[label] = dict(items=len(panel), authors=len(set(r["author"] for r in panel)),
                             inputs_sha256=digest(panel),
                             distinct={k: len(set(r[k] for r in panel))
                                       for k in ("length", "brevity", "recurrence")})
    return result


if __name__ == "__main__":
    print(json.dumps(manifest(prepare(sys.argv[1])), indent=2, sort_keys=True))
