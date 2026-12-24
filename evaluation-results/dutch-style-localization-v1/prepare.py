"""Text-only baseline commitments for first-person Dutch listening clips."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
from itertools import groupby
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

PINS = {"ymd5z":"b4ca7289e89d8b6b4728797bab18d3f78cbd0b526b90ec77c0874c775f9d8d2e","zrpw7":"1988b08c56015de0921ac04a3c034f6cab64c68105bb382122342b09c3a27baa"}


def table(path, key, sheet):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != PINS[key]:
        raise ValueError("Different OSF workbook")
    with ZipFile(BytesIO(raw)) as z:
        strings = ["".join(s.itertext()) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        rows = ET.fromstring(z.read(f"xl/worksheets/sheet{sheet}.xml")).findall(".//{*}row")
    header = [strings[int(c.findtext("{*}v"))] for c in rows[0][:29]]
    prefix = "lit" if key == "ymd5z" else "emo"
    if header != ["word", "rating segment"] + [f"{prefix}_rater{i}" for i in range(1, 28)]:
        raise ValueError("Wrong rater columns")
    for row in rows[1:]:
        text = strings[int(row[0].findtext("{*}v"))]
        yield int(row[1].findtext("{*}v")), text, row


def blocks(style, emotion, sheet=1):
    items = []
    for a, b in zip(table(style, "ymd5z", sheet), table(emotion, "zrpw7", sheet), strict=True):
        if a[:2] != b[:2]:
            raise ValueError("Unmatched transcript")
        items.append(a[:2])
    for clip, group in groupby(items, key=lambda x: x[0]):
        words = [re.sub(r"^\d+:\s*", "", x[1]) for x in group]
        n = len(words)
        k = (n+5)//10
        for j in range(k):
            yield clip, j, words[j*n//k:(j+1)*n//k]


def features(parts):
    def clean(word):
        return "".join(c for c in word.casefold() if c.isalpha())

    freq = Counter(clean(w) for _, _, span in parts for w in span)
    for clip, pos, span in parts:
        words = list(map(clean, span))
        n = len(words)
        pairs = sum(bool(a) and a[:1] == b[:1] for a,b in zip(words, words[1:]))
        yield dict(later=pos, length=F(sum(map(len, words)), n),
                   rarity=sum(F(1, freq[w]) for w in words)/n,
                   punctuation=F(sum(any(c in ".,;:!?" for c in w) for w in span), n),
                   echo=F(pairs, n-1), constant=0)


def manifest(style, emotion):
    data = dict(workbooks=PINS)
    for sheet, name in [(1, "DH_1st"), (2, "DM_1st")]:
        parts = list(blocks(style, emotion, sheet))
        sizes = Counter(str(c) for c, _, _ in parts)
        obj = [parts, list(features(parts))]
        data[name] = dict(words=sum(len(w) for _, _, w in parts), spans=len(parts),
                          per_clip=sizes, input_sha256=sha256(json.dumps(
                              obj, sort_keys=True, default=str).encode()).hexdigest())
    return data


if __name__ == "__main__":
    print(json.dumps(manifest(*sys.argv[1:]), indent=2, sort_keys=True))
