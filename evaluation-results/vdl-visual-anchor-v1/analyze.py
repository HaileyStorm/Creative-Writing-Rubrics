"""Compare committed token choices with the two complete Oz span annotations."""
from collections import Counter, defaultdict
import json
import sys

import numpy as np

from freeze import project, archive, ROOT, HERE, CHAPTERS

CONTROLS = ("constant", "single", "center", "length")


def mask(z, chapter, annotator, text, counts):
    flags = bytearray(len(text))
    name = ROOT + f"annotations/brat/annotator{annotator}/woz_chap{chapter:02}.ann"
    ids = set()
    for line in z.read(name).decode().splitlines():
        if line.startswith("#"):
            continue
        key, spec, quote = line.split("\t", 2)
        kind, positions = spec.split(" ", 1)
        if not key.startswith("T") or kind != "VDL" or key in ids:
            raise ValueError("Unexpected brat record")
        ids.add(key)
        intervals = [tuple(map(int, pair.split())) for pair in positions.split(";")]
        if " ".join(text[i:j] for i,j in intervals) != quote:
            raise ValueError("Unmatched source span")
        counts["records"] += 1
        counts["discontinuous"] += int(len(intervals) > 1)
        for i, j in intervals:
            if not 0 <= i < j <= len(text):
                raise ValueError("Invalid offsets")
            flags[i:j] = bytes([1])*(j-i)
    return flags


def measure(outputs, z):
    coverage = {a: Counter() for a in (1, 2)}
    agreement = Counter()
    by_method = defaultdict(lambda: defaultdict(list))
    for chapter, (text, rows) in outputs.items():
        masks = {a: mask(z, chapter, a, text, counts) for a, counts in coverage.items()}
        for spans, choices in rows:
            marked = {}
            for a, counts in coverage.items():
                flags = masks[a]
                marked[a] = {(i,j) for i,j in spans if all(flags[i:j])}
                counts["partial_words"] += sum(any(flags[i:j]) and not all(flags[i:j]) for i,j in spans)
                if not spans:
                    counts["no_tokens"] += 1
                elif not marked[a]:
                    counts["unmarked"] += 1
                elif len(marked[a]) == len(spans):
                    counts["fully_marked"] += 1
                elif not set(choices["constant"]) & marked[a]:
                    counts["lost_marked"] += 1
                elif not set(choices["constant"]) - marked[a]:
                    counts["lost_unmarked"] += 1
                else:
                    counts["eligible"] += 1
                    for k, winners in choices.items():
                        by_method[k][a, chapter].append(len(marked[a].intersection(winners))/len(winners))
                        counts["ties_"+k] += int(len(winners) > 1)
            agreement["both"] += len(marked[1] & marked[2])
            agreement["one_only"] += len(marked[1] ^ marked[2])
            agreement["neither"] += len(spans) - len(marked[1] | marked[2])
    agreement["iou"] = agreement["both"]/(agreement["both"]+agreement["one_only"])
    agreement["agreement"] = 1-agreement["one_only"]/(agreement["both"]+agreement["neither"]+agreement["one_only"])
    return coverage, agreement, by_method


def analyze(path, norms):
    outputs, pins = project(path, norms)
    if pins != json.loads((HERE/"manifest.json").read_bytes()):
        raise ValueError("Different predictions")
    with archive(path) as z:
        coverage, agreement, scores = measure(outputs, z)
    cells = [[len(scores["visual"][a,c]) for c in CHAPTERS] for a in (1,2)]
    if not all(min(row) > 0 for row in cells):
        raise ValueError("Incomplete chapter support")
    values = {k: np.array([[np.mean(table[a,c]) for c in CHAPTERS] for a in (1,2)])
              for k, table in scores.items()}
    weights = np.random.default_rng(20190521).multinomial(8, [.125]*8, 10000)/8

    def stats(x):
        chapters = x.mean(axis=0)
        omit = (chapters.sum() - chapters)/7
        return dict(point=float(chapters.mean()), annotators=x.mean(axis=1).tolist(),
                    ci95=np.percentile(weights @ chapters, [2.5,97.5]).tolist(),
                    omit_chapter=[float(min(omit)), float(max(omit))])

    gaps = {k: stats(values["visual"] - v) for k,v in values.items() if k != "visual"}
    passed = (all(sum(row) >= 100 for row in cells) and all(
        gaps[k]["point"] >= .05 and gaps[k]["ci95"][0] > 0 and min(gaps[k]["annotators"]) > 0
        for k in CONTROLS))
    return dict(coverage=coverage, agreement=agreement, per_chapter=cells, screen=passed,
                estimates={k:stats(v) for k,v in values.items()}, visual_minus=gaps,
                seed=20190521, draws=10000)


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]), sort_keys=True, indent=2, allow_nan=False))
