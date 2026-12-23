"""Shared-annotator sensitivity on the opened HANNA 11-story repeat panel."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys

from rank_stability import HBQ, HERE, PROFILE, READER, sign

ANNOTATIONS = "ae162603a8e9f593fcd9ca502e6ecb1014463be361f354bfdb7dd2de9d02cab0"
AXES_PROFILE = "91c1751d2d6070b795990db9c7278d22bb68eaae3d9239478f009055210d451b"


def checked(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Unexpected input: " + path.name)
    return json.loads(raw)


def mean(ratings, ids, axis=None):
    values = [sum(ratings[w]) if axis is None else ratings[w][axis] for w in ids]
    return Fraction(sum(values), len(values)*(6 if axis is None else 1))


def methods(panel, pairs):
    result = {}
    for name, scores in panel.items():
        counts = Counter()
        for lo, hi, direction in pairs:
            votes = [direction*sign(b-a) for a,b in zip(scores[lo], scores[hi], strict=True)]
            for label, value in (("correct",1), ("tied",0), ("wrong",-1)):
                counts[label] += votes.count(value)
                counts["all_five_"+label] += votes.count(value) == 5
        n = 5*len(pairs)
        result[name] = dict(counts, trials=n,
                            credit=(counts["correct"] + .5*counts["tied"])/n if n else None)
    return result


def cohort(items, panel, human, ratings, workers, axes):
    pairs = list(combinations(sorted(items, key=human.get), 2))
    disagreements = [(l,h) for l,h in pairs if all(x > y for x,y in zip(panel[HBQ][l],panel[HBQ][h]))]
    result = {}
    for label, subset in (("all", pairs), ("unanimous_cwr_errors", disagreements)):
        if not subset:
            result[label] = None
            continue
        matched, individual = [], []
        coverage, omitted, axes_votes, common, worker_votes = Counter(), Counter(), {}, Counter(), Counter()
        shared_workers = set()
        for lo,hi in subset:
            a,b = ratings[lo],ratings[hi]
            if mean(a,a) >= mean(b,b):
                raise ValueError("Aggregate order differs")
            both = a.keys() & b.keys()
            coverage[len(both)] += 1
            shared_workers.update(both)
            omissions = [sign(mean(b,b.keys()-{w}) - mean(a,a.keys()-{w})) for w in workers]
            omitted.update(omissions)
            for index,axis in enumerate(axes):
                axes_votes.setdefault(axis,Counter())[sign(mean(b,b,index)-mean(a,a,index))] += 1
            if not both:
                continue
            direction = sign(mean(b,both)-mean(a,both))
            common[direction] += 1
            if direction:
                matched.append((lo,hi,direction))
            for w in both:
                vote = sign(sum(b[w])-sum(a[w]))
                worker_votes[vote] += 1
                if vote:
                    individual.append((lo,hi,vote))
        result[label] = dict(pairs=len(subset), shared_ids=len(shared_workers),
                             common_workers_per_pair=coverage, all_worker_omissions=omitted,
                             aggregate_axis_directions=axes_votes, shared_mean_directions=common,
                             shared_individual_directions=worker_votes,
                             original_on_matched=methods(panel,[(l,h,1) for l,h,_ in matched]),
                             shared_means=methods(panel,matched), individual=methods(panel,individual))
    return result


def analyze(root, contract, annotations):
    if sha256((HERE/"analyze.py").read_bytes()).hexdigest() != READER:
        raise ValueError("Reader differs")
    profile = checked(HERE/"profile.json", PROFILE)
    axes = checked(HERE.parent/"hbq-historical-annotator-sensitivity-v1/profile.json", AXES_PROFILE)["axes"]
    rows = checked(annotations, ANNOTATIONS)
    ratings = {"hanna-"+k:{r["worker_id"]:r["values"] for r in v} for k,v in rows.items()}
    workers = set().union(*ratings.values())
    panel, _, groups, human, _ = runpy.run_path(str(HERE/"analyze.py"))["load_inputs"](
        root.resolve(), contract.resolve(), profile)
    if (set(ratings) != set(human) or len(workers) != 7 or len(axes) != 6
            or any(len(v)!=3 or abs(mean(v,v)-human[i])>Fraction(1,10**12) for i,v in ratings.items())):
        raise ValueError("Human aggregate or membership differs")
    return dict(annotations=ANNOTATIONS, axes_profile=AXES_PROFILE, reader=READER, profile=PROFILE,
                cohorts={k:cohort(items,panel,human,ratings,workers,axes) for k,items in groups.items()})


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),sort_keys=True,indent=2,allow_nan=False))
