from html.parser import HTMLParser
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import re, json, sys

class Table(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows.append([])
        if tag == "td":
            self.cell = []
        if tag == "br" and self.cell is not None:
            self.cell.append(" ")

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "td":
            self.rows[-1].append(" ".join("".join(self.cell).split()))
            self.cell = None


def tokens(text):
    return re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)*", text.replace("’", "'").casefold())


def parse(raw):
    parser = Table()
    parser.feed(raw.decode("utf-8"))
    return [r for r in parser.rows if r]

TABLE = "a7993e7d572ced4514db65a5705ff795d76ad402c6efbbb28bdfe7f40ffd0fe8"
SEEN = {"Pound, Ezra", "Whitman, Walt", "Heaney, Seamus"}


def cases(path):
    rows = parse(Path(path).read_bytes())
    if sha256(json.dumps(rows).encode()).hexdigest() != TABLE:
        raise ValueError("VILD table differs from frozen snapshot")
    # Use author and title to keep works together. Merge repeated excerpts
    # so a second marked image cannot silently become a negative.
    grouped = defaultdict(set)
    rejected = Counter()
    for r in rows:
        text = r[2]
        match = re.fullmatch(r"([^\[\]]*)\[([^\[\]]+)\]([^\[\]]*)", text)
        if not match:
            rejected["no_single_span"] += 1
            continue
        left, marked, right = map(tokens, match.groups())
        if not marked or marked != tokens(r[1]):
            rejected["different_mark"] += 1
            continue
        words = tuple(tokens(text.replace("[","").replace("]","")))
        if words != tuple(left + marked + right) or not r[4] or not r[5]:
            rejected["ambiguous_boundary"] += 1
            continue
        grouped[r[4],r[5],r[6],words].update(range(len(left), len(left)+len(marked)))
    authors = sorted({a for a,_,_,_ in grouped} - SEEN,
                     key=lambda a: sha256(("vild-anchors-v1:" + a).encode()).digest())
    reserve = set(authors[::2])
    panels = {"development": [], "reserve": []}
    for (author, title, genre, words), marked in grouped.items():
        if len(marked) == len(words):
            rejected["fully_marked_context"] += 1
            continue
        panels["reserve" if author in reserve else "development"].append(
            (author, title, genre, words, sorted(marked)))
    for field in (0, 1, 3):
        a, b = [{row[field] for row in panel} for panel in panels.values()]
        if a & b:
            raise ValueError("Shared author, title or transcript across panels")
    return panels, rejected, len(grouped)


def summary(path):
    panels, rejected, groups = cases(path)
    output = dict(rejected=rejected, distinct_contexts=groups)
    for k, rows in panels.items():
        output[k] = dict(authors=len({r[0] for r in rows}), works=len({r[:2] for r in rows}),
                         contexts=len(rows), genres=Counter(r[2] for r in rows),
                         pin=sha256(json.dumps(rows).encode()).hexdigest())
    return output


if __name__ == "__main__":
    print(json.dumps(summary(sys.argv[1]), indent=2, sort_keys=True))
