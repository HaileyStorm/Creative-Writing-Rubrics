"""Project the frozen VILD signals from transcript bytes only, before opening annotations."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import runpy
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "vild-image-localization-v1"
ZIP = "8e74b72a239ad7e0784dfb79efe715233a126b7fc3262fcec1991d354e28b57c"
CHAPTERS = tuple(range(1, 16, 2))
ROOT = "R20190521/woz/"


def digest(data):
    return sha256(data).hexdigest()


def archive(path):
    raw = Path(path).read_bytes()
    if digest(raw) != ZIP:
        raise ValueError("Wrong VDL archive")
    return ZipFile(BytesIO(raw))


def project(path, norms):
    for name, pin in {
        "analyze.py": "d3a6f10018c363b2854da9e0e3af291783ea4660d3f1cedc4835f19e987baa03",
        "design.py": "3fd01c82a80ce549e3971af31da4dbfa959b0843ccb7e9dabc3937e5f1597c9c",
    }.items():
        if digest((OLD/name).read_bytes().replace(b"\r\n", b"\n")) != pin:
            raise ValueError("Changed VILD predictor")
    sys.path.insert(0, str(OLD))
    try:
        api = runpy.run_path(str(OLD/"analyze.py"))
    finally:
        sys.path.pop(0)
    lex = api["lexicon"](norms)
    tokenize = runpy.run_path(str(OLD/"design.py"))["tokens"]
    outputs, pins = {}, {}
    with archive(path) as z:
        for chapter in CHAPTERS:
            text = z.read(ROOT + f"corpus/woz_chap{chapter:02}.txt").decode("ascii")
            offset = 0
            rows = []
            for line in text.splitlines(keepends=True):
                spans = [(offset+m.start(), offset+m.end()) for m in re.finditer(
                    r"[^\W\d_]+(?:'[^\W\d_]+)*", line)]
                words = [text[i:j].casefold() for i,j in spans]
                if words != tokenize(line):
                    raise ValueError("Tokenizer divergence")
                values = api["predictions"](words, lex)
                choices = {}
                for k in ("visual", "single", "length", "center", "later", "constant", "one", "two"):
                    maximum = max((v[k] for v in values.values()), default=None)
                    choices[k] = [spans[i] for i,v in values.items() if v[k] == maximum]
                rows.append((spans, choices))
                offset += len(line)
            outputs[chapter] = (text, rows)
            pins[str(chapter)] = dict(lines=len(rows), tokens=sum(len(s) for s,_ in rows),
                matched=sum(len(v["constant"]) for _,v in rows),
                text=digest(text.encode()), predictions=digest(json.dumps(rows,sort_keys=True).encode()))
    return outputs, dict(archive=ZIP, norms=api["NORMS"], chapters=pins)


if __name__ == "__main__":
    print(json.dumps(project(*sys.argv[1:])[1], sort_keys=True, indent=2))
