"""DH only. Use spreadsheet coordinates: skipped clips omit cells entirely."""
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import sys

from prepare import PINS, blocks, features, manifest, table


def avg(values):
    return sum(values, F()) / len(values)


def direction(x, y):
    return (x > y) - (x < y)


def panel(path, key, parts, high):
    cols = [chr(i) for i in range(67, 91)] + ["AA", "AB", "AC"]
    rows = iter(table(path, key, 1))
    membership, spans = {}, []
    count = 0
    for clip, _, words in parts:
        totals = {}
        for word in words:
            actual, _, row = next(rows)
            ratings = {c.get("r").rstrip("0123456789"): int(c.findtext("{*}v"))
                       for c in row if c.get("r").rstrip("0123456789") in cols}
            if (clip != actual or not ratings or not all(1 <= x <= high for x in ratings.values())
                    or membership.setdefault(clip, set(ratings)) != set(ratings)):
                raise ValueError("Invalid rating or partial clip")
            for k, v in ratings.items():
                totals[k] = totals.get(k, 0) + v
            count += len(ratings)
        spans.append({k: F(v, len(words)) for k, v in totals.items()})
    if next(rows, None) is not None:
        raise ValueError("Incomplete span coverage")
    sizes = list(map(len, membership.values()))
    values = [avg(r.values()) for r in spans]
    return spans, values, dict(word_ratings=count, missed_clips=sum(27-s for s in sizes),
                               listeners=[min(sizes), max(sizes)], floor=values.count(1),
                               ceiling=values.count(high), near_floor=sum(10*(v-1) <= high-1 for v in values),
                               near_ceiling=sum(10*(high-v) <= high-1 for v in values))


def summarize(events):
    right = sum(x > 0 for _, x in events)
    wrong = sum(x < 0 for _, x in events)
    n = len(events)
    def credit(seq):
        return .5 + .5*sum(seq)/len(seq)
    omitted = [credit([x for c, x in events if c != cut]) for cut in range(1, 10)]
    return dict(n=n, right=right, tied=n-right-wrong, wrong=wrong,
                credit=credit([x for _, x in events]), omit_clip=[min(omitted), max(omitted)])


def analyze(style, emotion):
    if manifest(style, emotion) != json.loads(Path(__file__).with_name("manifest.json").read_bytes()):
        raise ValueError("Input commitment differs")
    parts = list(blocks(style, emotion))
    ratings, target, coverage = panel(style, "ymd5z", parts, 2)
    _, intensity, emo_coverage = panel(emotion, "zrpw7", parts, 7)
    vectors = list(features(parts))
    predictions = {k: [r[k] for r in vectors] for k in vectors[0]}
    predictions["emotion"] = intensity
    pooled, opposing = ({k: [] for k in predictions} for _ in range(2))
    listeners = {k: [] for k in [*predictions, "peers"]}
    pairs = ties = missing = slots = individual_ties = 0
    for i, j in combinations(range(len(parts)), 2):
        clip = parts[i][0]
        if clip != parts[j][0]:
            continue
        pairs += 1
        d = direction(target[i], target[j])
        order = {k: direction(x[i], x[j]) for k, x in predictions.items()}
        if d:
            for k, v in order.items():
                pooled[k].append((clip, d*v))
                if d*order["emotion"] < 0:
                    opposing[k].append((clip, d*v))
        else:
            ties += 1
        a, b = ratings[i], ratings[j]
        missing += 27-len(a)
        total = sum(a.values()) - sum(b.values())
        for reader in a:
            diff = a[reader]-b[reader]
            if not diff:
                individual_ties += 1
                continue
            slots += 1
            sign = direction(diff, 0)
            listeners["peers"].append((clip, sign*direction(total-diff, 0)))
            for k, v in order.items():
                listeners[k].append((clip, sign*v))
    return dict(story="DH_1st", spans=len(parts), clips=9, pairs=pairs, ties=ties,
                style=coverage, emotion=emo_coverage, missing_reader_pairs=missing,
                reader_ties=individual_ties, strict_reader_pairs=slots,
                panel={k: summarize(v) for k, v in pooled.items()},
                opposing={k: summarize(v) for k, v in opposing.items() if k != "emotion"},
                individual={k: summarize(v) for k, v in listeners.items()})


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]), indent=2, sort_keys=True))
