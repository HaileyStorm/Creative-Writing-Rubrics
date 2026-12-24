"""Score frozen selections against validation box links, grouped by image."""
from collections import Counter
import json
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np

from freeze import HERE, METHODS, project


def analyze(archive, val, unrelated, norms):
    outputs, pins = project(archive, val, unrelated, norms)
    if pins != json.loads((HERE/"manifest.json").read_bytes()):
        raise ValueError("Prediction freeze mismatch")
    coverage, ties = Counter(), Counter()
    names = (*METHODS, "phrase")
    scores = []
    with ZipFile(archive) as z:
        for key, rows in outputs.items():
            tree = ElementTree.fromstring(z.read(f"Annotations/{key}.xml"))
            boxed = {name.text for obj in tree.findall("object") if obj.find("bndbox") is not None
                     for name in obj.findall("name")}
            if "0" in boxed or None in boxed:
                raise ValueError("Missing chain identifier")
            group = []
            for ids, choices in rows:
                positive = {i for i, v in enumerate(ids) if v in boxed}
                pool = set(choices["constant"])
                if not positive:
                    coverage["no_boxed_word"] += 1
                elif not pool & positive:
                    coverage["no_matched_positive"] += 1
                elif not pool - positive:
                    coverage["no_matched_negative"] += 1
                else:
                    coverage["eligible"] += 1
                    ties.update(k for k in names if len(choices[k]) > 1)
                    group.append([len(positive.intersection(choices[k]))/len(choices[k]) for k in names])
            if group:
                scores.append(np.mean(group, axis=0))
    data = np.array(scores)
    rng = np.random.default_rng(20261223)
    samples = np.vstack([data[rng.integers(len(data), size=(100, len(data)))].mean(axis=1)
                         for _ in range(100)])

    def summary(values, draws):
        return dict(point=float(values.mean()), ci95=np.percentile(draws, [2.5, 97.5]).tolist())

    credit = {k: summary(data[:, j], samples[:, j]) for j,k in enumerate(names)}
    gaps = {k: summary(data[:, 0]-data[:, j], samples[:, 0]-samples[:, j])
            for j,k in enumerate(names) if j}
    passed = len(data) >= 800 and all(gaps[k]["point"] >= .05 and gaps[k]["ci95"][0] > 0
                                     for k in METHODS[1:])
    return dict(coverage=coverage, images=len(data), ties=ties, credit=credit, visual_minus=gaps,
                screen=passed, draws=10000, seed=20261223)


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]), indent=2, sort_keys=True, allow_nan=False))
