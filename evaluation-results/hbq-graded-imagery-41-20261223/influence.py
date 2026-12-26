"""Descriptive concentration of repeated errors; no new grading."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys

from combine import REPEAT
from repeat_metrics import FIRST, SCALES, load, matched_inputs


def analyze(study):
    original, repeat = study/"predictions-v1.private.json", study/"repeat-v1.private.json"
    a, b, votes, _ = matched_inputs(original, repeat, study/"reader-means-v1.private.json", REPEAT)
    means = {i: Fraction(int(t.sum()), int((t > 0).sum())) for i, t in enumerate(votes) if t.any()}
    pairs = [(i,j) if means[i] > means[j] else (j,i) for i,j in combinations(means, 2)
             if means[i] != means[j]]
    if len(means) != 40 or len(pairs) != 779:
        raise ValueError("Unexpected panel")

    def tally(good, bad, omit=None):
        right, wrong, n = [sum(omit not in pair for pair in rows) for rows in (good, bad, pairs)]
        return dict(right=right, wrong=wrong, strict=n, net=(right-wrong)/n)

    out, errors, peaks, nets = {}, {}, {}, {}
    for key in SCALES:
        good = [(i,j) for i,j in pairs if all(t[i][key] > t[j][key] for t in (a,b))]
        bad = [(i,j) for i,j in pairs if all(t[i][key] < t[j][key] for t in (a,b))]
        counts = Counter(k for pair in bad for k in pair)
        worst, hits = counts.most_common(1)[0]
        if list(counts.values()).count(hits) != 1:
            raise ValueError("No unique most involved item")
        panels = [tally(good, bad, i) for i in means]
        errors[key] = set(bad)
        peaks[key] = worst
        nets[key] = [panel["net"] for panel in panels]
        majority = Counter()
        pooled = Counter()
        for i,j in bad:
            diff = votes[i]-votes[j]
            common = (votes[i] > 0) & (votes[j] > 0)
            yes = int(sum(common & (diff > 0)))
            no = int(sum(common & (diff < 0)))
            majority["against" if yes > no else "with" if yes < no else "tie"] += 1
            pooled.update(against=yes, with_model=no, tied=int(sum(common & (diff == 0))),
                          missing=int(sum(~common)))
        out[key] = dict(full=tally(good, bad), items_in_errors=len(counts), most_involved=hits,
                        lower_scored=sum(i == worst for i,j in bad), omit_most=tally(good, bad, worst),
                        leave_one_out={k: [min(p[k] for p in panels), max(p[k] for p in panels)]
                                       for k in ("right", "wrong", "net")},
                        majority={k: majority[k] for k in ("against", "with", "tie")},
                        reader_slots=dict(pooled))
        if key == "cwr":
            out[key]["no_answers_on_most_involved"] = [
                sorted(k.split(".")[-1] for k,v in load(path,pin)["rows"][worst]["cwr"]["states"].items()
                       if v == "NO") for path,pin in ((original,FIRST),(repeat,REPEAT))]
    common = errors["graded"] & errors["confidence"] & errors["direct"]
    peak = peaks["direct"]
    gaps = {}
    for key in ("cwr", "graded", "confidence"):
        deltas = [x-y for x,y in zip(nets["direct"], nets[key], strict=True)]
        gaps[key] = [min(deltas), max(deltas)]
    return dict(methods=out, direct_minus_net_ranges=gaps,
                shared_alternative_peak=peak == peaks["graded"] == peaks["confidence"],
                different_cwr_peak=peak != peaks["cwr"], shared_alternative_errors=len(common),
                shared_on_direct_peak=sum(peak in pair for pair in common),
                shared_by_all=len(common & errors["cwr"]))


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1])), sort_keys=True, indent=2, allow_nan=False))
