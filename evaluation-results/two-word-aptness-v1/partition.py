"""Group the OSF Norms table without interpreting numeric fields."""
import csv
from hashlib import sha256
import io
from pathlib import Path
import sys

SOURCE = "9349887e8247c275d89cd74a1dc5b53ce4ad8f5b17caac5d7cdfc98f1a5ba7e0"


def partition(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != SOURCE:
        raise ValueError("Unexpected Norms.csv")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf8"))))
    groups = []
    for i, row in enumerate(rows):
        words = {row[k].casefold() for k in ("modifier", "head")}
        ids = {i}
        for w, g in groups[:]:
            if words & w:
                groups.remove((w, g))
                words.update(w)
                ids.update(g)
        groups.append((words, ids))
    if len(rows) != 300 or len(groups) != 148:
        raise ValueError("Unexpected inventory")
    groups.sort(key=lambda g: sha256("\n".join(sorted(g[0])).encode()).digest())
    dev = [sorted(ids) for _, ids in groups[::2]]
    return dev, {i: rows[i] for g in dev for i in g}


def segments(row):
    words = [row[k].casefold() for k in ("modifier", "head")]
    text = row["context"]
    phrase = " ".join(words)
    if text.lower().count(phrase) != 1:
        return None
    n = text.lower().index(phrase)
    return text[:n], words, text[n+len(phrase):]


if __name__ == "__main__":
    groups, rows = partition(sys.argv[1])
    print(len(groups), len(rows), sum(segments(r) is not None for r in rows.values()),
          sum(len(g)*(len(g)-1)//2 for g in groups))
