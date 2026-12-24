"""Score a complete local DH prediction set against the frozen listener panel."""
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import sys

from analyze import avg, direction, panel, summarize
from prepare import F, blocks, features, manifest
from predict import HERE, MODEL, TOKENIZER


def scores(parts, data):
    seen = {}
    rows = []
    for (clip, pos, words), row in zip(parts, data["rows"], strict=True):
        values = row["values"]
        if (clip, pos, len(words)) != (row["clip"], row["pos"], len(values)):
            raise ValueError("Unmatched span")
        for word, (n, base, short, full) in zip(words, values, strict=True):
            if (type(n) is not int or n < 1 or seen.setdefault(word, (n, base)) != (n, base)
                    or not all(math.isfinite(v) and v >= 0 for v in (base, short, full))):
                raise ValueError("Invalid word prediction")
        means = [avg([F(str(y)) for y in x]) for x in zip(*values, strict=True)]
        pieces, base, short, full = means
        rows.append(dict(pieces=pieces, isolated=base, four=short, eight=full, excess=full-base))
    if data["calls"] != 2*sum(len(w) for _, _, w in parts) + data["unique_isolated"]:
        raise ValueError("Wrong number of mask evaluations")
    predictions = {k: [r[k] for r in rows] for k in rows[0]}
    predictions["length"] = [r["length"] for r in features(parts)]
    return predictions


def difference(primary, baseline):
    if [c for c, _ in primary] != [c for c, _ in baseline]:
        raise ValueError("Unmatched comparisons")
    pairs = [(c, (a-b)/2) for (c, a), (_, b) in zip(primary, baseline)]
    def gap(cut):
        v = [x for c, x in pairs if c != cut]
        return sum(v)/len(v)
    omissions = [gap(c) for c in range(1, 10)]
    return dict(point=gap(None), omit_clip=[min(omissions), max(omissions)])


def compare(style, emotion, path):
    raw = Path(path).read_bytes()
    data = json.loads(raw)
    inputs = manifest(style, emotion)
    if (inputs != json.loads((HERE/"manifest.json").read_bytes())
            or data["input_sha256"] != inputs["DH_1st"]["input_sha256"]
            or data["model"] != MODEL or data["tokenizer"] != TOKENIZER):
        raise ValueError("Input or model mismatch")
    parts = list(blocks(style, emotion))
    pred = scores(parts, data)
    ratings, target, _ = panel(style, "ymd5z", parts, 2)
    _, intensity, _ = panel(emotion, "zrpw7", parts, 7)
    groups = {name: {k: [] for k in pred} for name in ("panel", "individual", "opposing")}
    discordant = []
    ranks = dict(stable=0, reversed=0, tied_twice=0, tied_once=0, right_both=0, wrong_both=0)
    for i, j in combinations(range(len(parts)), 2):
        c = parts[i][0]
        if parts[j][0] != c:
            continue
        orders = {k: direction(x[i], x[j]) for k, x in pred.items()}
        h = direction(target[i], target[j])
        a, b = orders["four"], orders["eight"]
        if a*b > 0:
            ranks["stable"] += 1
            ranks["right_both"] += int(h*a > 0)
            ranks["wrong_both"] += int(h*a < 0)
        elif a*b < 0:
            ranks["reversed"] += 1
        else:
            ranks["tied_twice" if a == b else "tied_once"] += 1
        if h and b*orders["length"] < 0:
            discordant.append((c, b*h))
        readers = [direction(x, ratings[j][k]) for k, x in ratings[i].items()]
        opposed = h*direction(intensity[i], intensity[j]) < 0
        for k, v in orders.items():
            if h:
                groups["panel"][k].append((c, h*v))
                if opposed:
                    groups["opposing"][k].append((c, h*v))
            groups["individual"][k].extend((c, r*v) for r in readers if r)
    drift = [abs(x-y) for x,y in zip(pred["four"], pred["eight"])]
    output = {name: {k: summarize(v) for k,v in g.items()} for name,g in groups.items()}
    gaps = {name: {k: difference(g["eight"], g[k]) for k in g if k != "eight"}
            for name,g in groups.items()}
    passed = (all(gaps["panel"][k]["omit_clip"][0] > 0 for k in ("length", "isolated"))
              and all(gaps[name]["length"]["point"] >= 0 for name in ("individual", "opposing")))
    previous = json.loads((HERE/"development.json").read_bytes())
    if not all(output[k]["length"] == previous[k]["length"] for k in groups):
        raise ValueError("Different listener panel")
    return dict(**output, eight_minus=gaps, context_ranks=ranks, screen=passed,
                disagreement=summarize(discordant), mean_drift=float(avg(drift)), max_drift=float(max(drift)),
                prediction_sha256=sha256(raw.replace(b"\r\n", b"\n")).hexdigest(),
                **{k: data[k] for k in ("model", "tokenizer", "input_sha256", "runtime",
                                        "tokenizers", "numpy", "threads", "calls", "unique_isolated")})


if __name__ == "__main__":
    print(json.dumps(compare(*sys.argv[1:]), indent=2, sort_keys=True, allow_nan=False))
