"""Freeze candidates on text only. Never select by the proposed class."""
import csv
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.visual_anchor import VisualAnchorLookup, _WORD

SOURCE = "cd08fd0f58f3ccc95541685fa0558b966702de50cc6c228dfbeb3c700741bf2b"


def project(source, norms):
    raw = Path(source).read_bytes()
    if sha256(raw).hexdigest() != SOURCE:
        raise ValueError("Unexpected passage source")
    lookup = VisualAnchorLookup(norms)
    with Path(norms).open(encoding="utf-8-sig", newline="") as f:
        lex = {r["Word"].casefold():(F(r["Visual.mean"]),F(r["Minkowski3.perceptual"]))
               for r in csv.DictReader(f)}
    rows, seen, pins = {}, set(), []
    for i,line in enumerate(raw.splitlines()):
        text = json.loads(line)["text"]
        identity = " ".join(text.casefold().split())
        if identity in seen:
            continue
        seen.add(identity)
        def key(w):
            return w.casefold().replace("’","'")
        words = [key(m.group()) for m in _WORD.finditer(text)]
        matched = set(words) & lex.keys()
        result = lookup.locate(text)
        if not matched:
            continue
        visual, sensory = [sorted((lex[w][j] for w in matched),reverse=True) for j in (0,1)]
        peak = lex[key(result["anchors"][0]["word"])][0]
        if peak != visual[0] or result["tokens"] != len(words):
            raise ValueError("Lookup disagreement")
        rows[i] = dict(cluster=sum(visual[:3]), peak=peak, sensory=sum(sensory[:3]),
                       length=len(words), constant=0)
        pins.append([i,sha256(text.encode()).hexdigest(),*[str(x) for x in rows[i].values()]])
    return rows, dict(source=SOURCE, records=len(raw.splitlines()), unique=len(seen),
                      matched=len(rows), norms=lookup.locate("")["norms_sha256"],
                      predictions=sha256(json.dumps(pins,separators=(",",":")).encode()).hexdigest())


if __name__ == "__main__":
    print(json.dumps(project(*sys.argv[1:])[1],sort_keys=True,indent=2))
