"""Compare coverage only; never convert or emit a rating."""
from collections import Counter
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
import sys
from zipfile import ZipFile

from prepare import prepare, sheets, tokens

PIN = "a7a3642ad20b51784e16de2f922d6e54cea9c2d92acacdefc1fea5fd8f4d99bc"


def key(text):
    return tuple(tokens(text))


def compare(path, workbook):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Unexpected Figurative Archive Data.zip")
    with ZipFile(BytesIO(raw)) as z:
        data = z.read("Data/dataset_literary.csv").decode("utf-8-sig")
    header, *rows = csv.reader(StringIO(data), delimiter=";")
    if len(rows) != 532 or any(len(r) != 35 for r in rows):
        raise ValueError("Unexpected literary table")
    new = [r for r in rows if r[32] == "Y"]
    print("MetaLiterary", Counter(r[6] for r in new))
    print("Populated norm cells", sum(bool(r[i]) for r in new for i in (*range(20,25), *range(26,31))))

    contexts = prepare(workbook)
    dev = {key(r["target"]) for r in contexts if not r["reserve"]}
    strings, sheet = next(sheets(workbook))
    for column, field in (("T", 24), ("AH", 30)):
        original = {}
        for row in sheet[3:]:
            cells = {c.get("r").rstrip("0123456789"): c for c in row}
            if "A" not in cells or cells["A"].get("t") != "s":
                continue
            if column in cells and cells[column].find("{*}v") is not None:
                target = strings[int(cells["A"].findtext("{*}v"))]
                original[key(target)] = cells[column].get("r")
        archive = {key(r[2]): r[0] for r in rows if r[field]}
        if len(archive) != sum(bool(r[field]) for r in rows):
            raise ValueError("Repeated normalized target")
        if column == "AH" and original.keys() != {key(r["target"]) for r in contexts}:
            raise ValueError("Workbook coverage differs from context table")
        print(header[field], len(original), len(archive), len(original.keys() & archive.keys()))
        print("Workbook only", sorted(original[k] for k in original.keys() - archive.keys()))
        print("Archive only", sorted(archive[k] for k in archive.keys() - original.keys()))
        print("Development overlap", len(dev & original.keys() & archive.keys()))


if __name__ == "__main__":
    compare(*sys.argv[1:])
