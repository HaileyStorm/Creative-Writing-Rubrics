"""Optimistic in-panel limits for any scalar function of verdicts alone."""
from itertools import combinations
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import image_components as source
from vividness_resolution import LOADER


def patterns(args, spec):
    name, live, n, _, pin, _, field = spec
    root = (args.live if field else args.studies) / name
    pred = json.loads(source.checked(root / f"predictions-v{2 if n == 25 else 1}.private.json", pin))
    for x in pred["rows"]:
        case = args.live / name / live / f"case-{x['ordinal']:03d}"
        score = json.loads(source.checked(case / "cwr/score.json", x["cwr"]["score_sha256"]))
        yield tuple(sorted((q["question_id"], q["verdict"]) for q in score["domains"][0]["questions"]))


def analyze(rows, states):
    n = len(rows)
    pairs = [(a, b) if rows[a]["reader"] > rows[b]["reader"] else (b, a)
             for a, b in combinations(range(n), 2) if rows[a]["reader"] != rows[b]["reader"]]
    i, j = np.array(pairs).T
    counts = np.random.default_rng(20261223).multinomial(n, np.full(n, 1/n), 4000)
    weights = np.vstack((np.ones(len(pairs), dtype=int), counts[:, i] * counts[:, j]))
    total = weights.sum(axis=1)
    ok = total > 0
    weights, total = weights[ok], total[ok]
    result = dict(poems=n, strict_pairs=len(pairs), undefined=int(sum(~ok)), inputs={})
    methods = {}
    for key in ("canonical", "confidence", "direct", "words"):
        signed = np.array([int(rows[a][key] > rows[b][key]) - int(rows[a][key] < rows[b][key])
                           for a, b in pairs])
        methods[key] = signed
    for name, codes in (("canonical_value", [r["canonical"] for r in rows]),
                        ("imagery_verdicts", [r["states"] for r in rows]),
                        ("six_verdicts", states)):
        # Permit even mutually inconsistent choices between different groups.
        # Each unordered group pair loses at least its minority-direction count.
        same = np.array([codes[a] == codes[b] for a, b in pairs])
        tied = weights[:, same].sum(axis=1)
        conflicts = np.zeros_like(total)
        groups = {}
        for k, (a, b) in enumerate(pairs):
            if same[k]:
                continue
            x, y = codes[a], codes[b]
            groups.setdefault(tuple(sorted((x, y))), ([], []))[int(x > y)].append(k)
        for forward, reverse in groups.values():
            conflicts += np.minimum(weights[:, forward].sum(axis=1), weights[:, reverse].sum(axis=1))
        bound = 1 - (.5*tied + conflicts)/total
        comparisons = {}
        for method, signed in methods.items():
            credit = .5 + .5*(weights @ signed)/total
            gap = credit - bound
            comparisons[method] = dict(credit=float(credit[0]), minus_bound=float(gap[0]),
                gap_interval=np.quantile(gap[1:], [.025, .975]).tolist(),
                within_equal_input_correct=int(sum(signed[same] > 0)),
                within_equal_input_wrong=int(sum(signed[same] < 0)),
                within_equal_input_tied=int(sum(signed[same] == 0)))
        result["inputs"][name] = dict(distinct=len(set(codes)), forced_ties=int(tied[0]),
            cross_group_minimum_errors=int(conflicts[0]), upper_credit=float(bound[0]),
            comparisons=comparisons)
    return result


if __name__ == "__main__":
    source.checked(Path(source.__file__), LOADER)
    args = SimpleNamespace(live=Path(sys.argv[1]), studies=Path(sys.argv[2]))
    panels = {spec[0]: analyze(source.panel(args, spec), list(patterns(args, spec)))
              for spec in source.SOURCES}
    print(json.dumps(dict(panels=panels, loader=LOADER, seed=20261223, draws=4000),
                     indent=2, sort_keys=True, allow_nan=False))
