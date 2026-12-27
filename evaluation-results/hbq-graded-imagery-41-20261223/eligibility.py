"""Inspect source structure only. No rating values or poem identifiers in output."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations, product
from io import StringIO
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

BOOK = "404c1c82489a0e7b538d13149997557f69f1639df3c11264fa46c7bda7bee8c1"
POEMS = "96dce2be83cabc5f2d5171b9546ae38badbf7516d09b71ac54ad3322d97fe7af"


def metadata(path):
    if sha256(path.read_bytes()).hexdigest()!=BOOK:
        raise ValueError("Workbook changed")
    with ZipFile(path) as z:
        with z.open("xl/sharedStrings.xml") as f:
            strings = ["".join(x.itertext()) for _,x in ET.iterparse(f) if x.tag.endswith("}si")]
        with z.open("xl/worksheets/sheet2.xml") as f:
            for _,r in ET.iterparse(f):
                if not r.tag.endswith("}row"):
                    continue
                cells = {}
                for c in r:
                    col = c.get("r")[0]
                    if col in "ABCD":
                        v = c.findtext("{*}v")
                        cells[col] = strings[int(v)] if c.get("t")=="s" else v
                r.clear()
                key = tuple(cells[k] for k in "ABCD")
                if not all(key):
                    raise ValueError("Missing metadata")
                yield key


def coverage(path):
    stream = metadata(path)
    if next(stream)!=("Sub","Type","Stim","Genre"):
        raise ValueError("Unexpected columns")
    by_genre = defaultdict(lambda:defaultdict(set))
    sizes = Counter()
    for reader,kind,item,genre in stream:
        if kind=="Poetry":
            by_genre[genre][item].add(reader)
            sizes[reader] += 1
    haiku,sonnet = (by_genre[k] for k in ("Haiku","Sonnet"))

    def summary(pairs):
        counts = Counter(len(a&b) for a,b in pairs)
        return dict(pairs=counts.total(),minimum=min(counts),maximum=max(counts),
                    no_overlap=counts[0],under_20=sum(n for k,n in counts.items() if k<20),
                    shared_reader_slots=sum(k*n for k,n in counts.items()))

    genres = {}
    for k,items in by_genre.items():
        panels = list(items.values())
        genres[k] = dict(items=len(items),readers=len(set.union(*panels)),
                         distinct_keys=sum(map(len,panels)),
                         within=summary(combinations(panels,2)))
    return dict(sha256=BOOK,genres=genres,reader_sizes=Counter(sizes.values()),
                rows=sizes.total(),readers=len(sizes),longest_key=max(map(len,set(haiku)|set(sonnet))),
                duplicates=sizes.total()-sum(g["distinct_keys"] for g in genres.values()),
                across=summary(product(haiku.values(),sonnet.values())))


def fields(raw):
    if sha256(raw).hexdigest()!=POEMS:
        raise ValueError("CSV changed")
    rows = list(csv.DictReader(StringIO(raw.decode("utf-8-sig"),newline="")))
    values = [r["imagery"].strip() for r in rows]
    return dict(sha256=POEMS,rows=len(rows),unique_texts=len({r["content"] for r in rows}),
                unique_links=len({r["poem_link-href"] for r in rows}),
                nonempty=sum(bool(v) for v in values),
                numeric=sum(bool(re.fullmatch(r"\d+(?:\.\d+)?",v)) for v in values),
                alphabetic_content=sum(any(c.isalpha() for c in v) for v in values))


if __name__=="__main__":
    print(json.dumps(dict(mehl=coverage(Path(sys.argv[1])),poemetric=fields(Path(sys.argv[2]).read_bytes())),
                     sort_keys=True,indent=2))
