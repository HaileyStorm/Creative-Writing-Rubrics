"""Check the application against frozen visual choices, without annotation access."""
import json
import sys

from freeze import HERE, project


def check(archive, norms):
    from hbqrs import VisualAnchorLookup

    lookup = VisualAnchorLookup(norms)
    chapters, pins = project(archive, norms)
    if pins != json.loads((HERE/"manifest.json").read_bytes()):
        raise ValueError("Unexpected study inputs")
    lines = matched = ties = empty = 0
    for text, rows in chapters.values():
        offset = 0
        for line, (tokens, choices) in zip(text.splitlines(keepends=True), rows, strict=True):
            result = lookup.locate(line)
            anchors = result["anchors"]
            spans = [(a["start"]+offset, a["end"]+offset) for a in anchors]
            if (spans != choices["visual"] or result["tokens"] != len(tokens)
                    or result["matched"] != len(choices["constant"])
                    or any(text[i:j] != a["word"] for (i,j),a in zip(spans, anchors))):
                raise ValueError("Application selection differs")
            offset += len(line)
            lines += 1
            matched += result["matched"]
            ties += len(spans) > 1
            empty += not spans
    return dict(lines=lines, matched=matched, ties=ties, empty=empty)


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parents[1]/"src"))
    print(check(*sys.argv[1:]))
