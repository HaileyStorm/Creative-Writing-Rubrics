"""Post-result audit of unfiltered suggestions on the already-open Oz chapters."""
from collections import Counter
import json
import sys

import numpy as np

from analyze import mask
from freeze import archive, CHAPTERS, HERE, project


def audit(path, norms):
    outputs, pins = project(path, norms)
    if pins != json.loads((HERE / "manifest.json").read_bytes()):
        raise ValueError("Different predictions")
    methods = ("visual", "single", "rare", "constant")
    cells = {name: [] for name in methods}
    coverage = Counter()
    contrasts = []
    with archive(path) as z:
        for chapter in CHAPTERS:
            text, rows = outputs[chapter]
            frequency = Counter(text[i:j].casefold() for spans, _ in rows for i, j in spans)
            flags = [mask(z, chapter, a, text, Counter()) for a in (1, 2)]
            chapter_scores = {name: [] for name in methods}
            differing = []
            for spans, choices in rows:
                coverage["lines"] += 1
                votes = {(i, j): sum(all(f[i:j]) for f in flags) for i, j in spans}
                shared = {s for s, n in votes.items() if n == 2}
                coverage["shared_possible"] += bool(shared)
                pool = choices["constant"]
                if not pool:
                    coverage["abstain"] += 1
                    continue
                coverage["suggestions"] += 1
                coverage["shared_in_pool"] += bool(shared.intersection(pool))
                counts = {s: frequency[text[s[0]:s[1]].casefold()] for s in pool}
                minimum = min(counts.values())
                picks = dict(choices, rare=[s for s in pool if counts[s] == minimum])
                for name in methods:
                    selected = picks[name]
                    hits = Counter(votes[s] for s in selected)
                    chapter_scores[name].append([hits[n] / len(selected) for n in (0, 1, 2)])
                    coverage["ties_" + name] += len(selected) > 1
                if picks["visual"] != picks["single"]:
                    differing.append(chapter_scores["visual"][-1][2] - chapter_scores["single"][-1][2])
            for name in methods:
                cells[name].append(np.mean(chapter_scores[name], axis=0))
            coverage["different"] += len(differing)
            contrasts.append(float(np.mean(differing)))

    weights = np.random.default_rng(20190521).multinomial(8, [.125]*8, 10000)/8

    def summarize(values):
        return dict(mean=float(np.mean(values)), chapters_positive=int(np.sum(np.array(values) > 0)),
                    ci95=np.percentile(weights @ values, [2.5, 97.5]).tolist())

    both = {k: np.array(v)[:, 2] for k, v in cells.items()}
    return dict(coverage=coverage,
                votes_0_1_2={k: np.mean(v, axis=0).tolist() for k, v in cells.items()},
                shared={k: summarize(v) for k, v in both.items()},
                shared_visual_minus={k: summarize(both["visual"] - v)
                                     for k, v in both.items() if k != "visual"},
                visual_minus_single_different_only=summarize(contrasts))


if __name__ == "__main__":
    print(json.dumps(audit(*sys.argv[1:]), sort_keys=True, indent=2, allow_nan=False))
