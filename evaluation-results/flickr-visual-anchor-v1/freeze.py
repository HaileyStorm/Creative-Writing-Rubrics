"""Reconstruct validation captions and commit predictions without reading XML."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "vild-image-localization-v1"
METHODS = ("visual", "single", "length", "center", "constant")


def caption(line, api, lex, counts):
    words, ids = [], []
    chain = None
    for token in line.split():
        if token.startswith("["):
            if chain is not None or not re.fullmatch(r"\[/EN#\d+/[^\s]+", token):
                raise ValueError("Unexpected phrase opening")
            chain = token.split("/")[1][3:]
            continue
        for word in re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)*", token):
            words.append(word.casefold())
            ids.append(chain)
        if token.endswith("]"):
            if chain is None:
                raise ValueError("Unexpected phrase end")
            chain = None
    if chain is not None:
        raise ValueError("Unclosed phrase")
    values = api["predictions"](words, lex)
    counts.update(captions=1, tokens=len(words), matched=len(values))
    choices = {}
    for key in METHODS:
        best = max((v[key] for v in values.values()), default=None)
        choices[key] = [i for i,v in values.items() if v[key] == best]
    choices["phrase"] = [i for i in values if ids[i] is not None]
    return ids, choices


def project(archive, val, unrelated, norms):
    pins = re.findall(r"^    ([0-9a-f]{64})$", (HERE/"PROTOCOL.md").read_text(encoding="utf8"), re.M)
    for path, pin in zip([archive, val, unrelated], pins, strict=True):
        if sha256(Path(path).read_bytes()).hexdigest() != pin:
            raise ValueError("Different data source")
    sys.path.insert(0, str(OLD))
    try:
        api = runpy.run_path(str(OLD/"analyze.py"))
    finally:
        sys.path.pop(0)
    lex = api["lexicon"](norms)
    keys = Path(val).read_text().split()
    if len(set(keys)) != 1000 or len(keys) != 1000:
        raise ValueError("Different validation membership")
    skip = {tuple(s.split()) for s in Path(unrelated).read_text().splitlines() if s and not s.startswith("#")}
    outputs, counts = {}, Counter()
    with ZipFile(archive) as z:
        for key in keys:
            rows = z.read(f"Sentences/{key}.txt").decode().splitlines()
            outputs[key] = []
            for n, line in enumerate(rows, 1):
                if (key, str(n)) in skip:
                    counts["unrelated"] += 1
                    continue
                outputs[key].append(caption(line, api, lex, counts))
    return outputs, dict(images=len(outputs), coverage=counts, norms=api["NORMS"],
                         predictions=sha256(json.dumps(outputs, sort_keys=True).encode()).hexdigest())


if __name__ == "__main__":
    print(json.dumps(project(*sys.argv[1:])[1], indent=2, sort_keys=True))
