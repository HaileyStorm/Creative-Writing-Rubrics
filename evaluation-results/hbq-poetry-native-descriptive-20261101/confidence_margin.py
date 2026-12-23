"""Post-hoc pairwise abstention on separate alignment and repeated-grade samples."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import matched_ranks as ranks

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hbq-poetry-image-components-20261223"))
import image_components as reader
from vividness_resolution import LOADER

MARGINS = (0, 1, 2, 5)


def direction(delta, margin):
    return int(delta > margin) - int(delta < -margin)


def alignment(rows, key):
    n = len(rows)
    pairs = [(a,b) for a in range(n) for b in range(n) if rows[a]["reader"] > rows[b]["reader"]]
    diffs = [100*(rows[a][key]-rows[b][key]) for a,b in pairs]
    i,j = np.array(pairs).T
    counts = np.random.default_rng(20261223).multinomial(n, np.full(n,1/n),4000)
    weights = counts[:,i] * counts[:,j]
    valid = weights.sum(axis=1)>0
    result = {}
    raw = np.sign(np.array(diffs, dtype=float))
    for m in MARGINS:
        signs = np.array([direction(x,m) for x in diffs])
        delta = (signs-raw)/2
        draws = (weights[valid] @ delta)/weights[valid].sum(axis=1)
        result[m] = dict(credit=float(.5+signs.mean()/2), ties=int(sum(signs==0)),
                         correct_lost=int(sum(delta<0)), errors_hidden=int(sum(delta>0)),
                         delta=float(delta.mean()), interval=np.quantile(draws,[.025,.975]).tolist())
    return dict(poems=n, strict_pairs=len(pairs), undefined=int(sum(~valid)), margins=result)


def stability(scores, ids, key):
    result = {}
    for m in MARGINS:
        counts = Counter()
        for a,b in combinations(sorted(ids),2):
            signs = {direction(scores[a,t][key]-scores[b,t][key],m) for t in range(3)}
            counts["reversal" if {-1,1} <= signs else "always_tied" if signs == {0}
                   else "intermittent_tie" if 0 in signs else "stable_strict"] += 1
        result[m] = {k:counts[k] for k in ("stable_strict","reversal","always_tied","intermittent_tie")}
    return result


def main(live, studies, report):
    reader.checked(Path(reader.__file__), LOADER)
    data = json.loads(reader.checked(report, ranks.PIN))
    form, scores, _ = ranks.profiles(data)
    ids = {a for a in form if form[a]==ranks.FREE and all("hbq" in scores[a,t] for t in range(3))}
    reused = {r["artifact_id"] for r in data["full_bank_profiles"] if r["unchanged_score_reused"]}
    args = SimpleNamespace(live=live, studies=studies)
    panels = {s[0]:reader.panel(args,s) for s in reader.SOURCES}
    out = dict(seed=20261223, draws=4000, report_sha256=ranks.PIN, reader_loader_sha256=LOADER)
    for key, projection in (("both","image_confidence"),("confidence","language_confidence")):
        out[projection] = dict(
            alignment={k:alignment([r for r in rows if key!="both" or
                       (r["concrete"] is not None and r["relation"] is not None)],key)
                       for k,rows in panels.items()},
            stability=stability(scores,ids,projection),
            excluding_reused=stability(scores,ids-reused,projection))
    print(json.dumps(out, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
