"""Compare exact source positions across verified imagery readings."""
from collections import Counter
from hashlib import sha256
from math import comb
import json
from pathlib import Path
import re
import sys

import numpy as np

from combine import REPEAT
from repeat_metrics import FIRST, SEED, DRAWS, load

QUESTIONS = ("image_concrete", "image_relation")
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")


def checked(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Input commitment differs")
    return raw


def locate(text, quotes, counts):
    words = list(WORD.finditer(text))
    selected = set()
    for quote in quotes:
        if not quote:
            counts["no_exact_quote"] += 1
            continue
        start = text.find(quote)
        if start < 0:
            counts["not_found"] += 1
        elif text.find(quote, start+1) >= 0:
            counts["ambiguous"] += 1
        else:
            counts["unique"] += 1
            selected.update(i for i, w in enumerate(words)
                            if start <= w.start() and w.end() <= start+len(quote))
    return selected


def selections(row, live, text, counts):
    case = live / row["case_id"]
    seal = load(case / "cwr.admitted.json", row["cwr"]["admission_sha256"])["seal"]
    raw = checked(case / "cwr/verdicts.jsonl", seal["verdicts_sha256"])
    output = {}
    for line in raw.splitlines():
        v = json.loads(line)
        key = v["question_id"].split(".")[-1]
        if key in QUESTIONS:
            verdict = v["verdict"]
            if row["cwr"]["states"][v["question_id"]] != verdict:
                raise ValueError("Verdict differs")
            quotes = [e.get("exact_quote") for e in v["evidence"]] if verdict == "YES" else []
            output[key] = verdict, locate(text, quotes, counts[key])
    resp = load(case / "graded/responses/batch-0001.attempt-0001.message.json",
                row["graded"]["response_sha256"])
    if resp["level"] != row["graded"]["score"]:
        raise ValueError("Grade differs")
    output["graded"] = resp["level"], locate(text, [resp["quote"]], counts["graded"])
    return output


def overlap(x, y):
    return len(x & y)/len(x | y)


def expected(n, x, y):
    """Expected intersection/union for independent uniform sets of fixed sizes."""
    a, b = len(x), len(y)
    return sum(comb(a, k)*comb(n-a, b-k)/comb(n, b)*k/(a+b-k)
               for k in range(max(0, a+b-n), min(a, b)+1))


def analyze(study, original, repeat):
    a, b = (load(study / name, pin)["rows"] for name, pin in
            [("predictions-v1.private.json", FIRST), ("repeat-v1.private.json", REPEAT)])
    methods = (*QUESTIONS, "graded")
    counts = {k: Counter() for k in methods}
    groups = {k: {s: Counter() for s in ("changed", "unchanged")} for k in methods}
    contrasts, sizes, rotations = [], [], []
    for x, y in zip(a, b, strict=True):
        if (x["case_id"], x["story_sha256"]) != (y["case_id"], y["story_sha256"]):
            raise ValueError("Unmatched source")
        text = checked(study / "prepared-v1" / x["case_id"] / "story.txt",
                       x["story_sha256"]).decode().rstrip()
        first = selections(x, original, text, counts)
        second = selections(y, repeat, text, counts)
        for key in methods:
            (s, p), (t, q) = first[key], second[key]
            group = groups[key]["unchanged" if s == t else "changed"]
            group["poems"] += 1
            if p and q:
                group["both"] += 1
                group["identical"] += int(p == q)
                group["disjoint"] += int(not p & q)
                group["at_least_half"] += int(overlap(p, q) >= .5)
                group["iou_sum"] += overlap(p, q)
        u, v, w, z = (panel[key][1] for panel in (first, second) for key in QUESTIONS)
        if u and v and w and z:
            same = (overlap(u,w)+overlap(v,z))/2
            crossed = (overlap(u,z)+overlap(v,w))/2
            contrasts.append((same, crossed))
            n = len(WORD.findall(text))
            sizes.append((expected(n,u,w)+expected(n,v,z)
                          -expected(n,u,z)-expected(n,v,w))/2)
            shifts = []
            for offset in range(n):
                p, q = ({(i+offset) % n for i in mask} for mask in (w, z))
                shifts.append((overlap(u,p)+overlap(v,q)-overlap(u,q)-overlap(v,p))/2)
            rotations.append(sum(shifts)/n)
    same, crossed = np.array(contrasts).T
    delta = same - crossed
    rng = np.random.default_rng(SEED)
    indices = rng.integers(len(delta), size=(DRAWS, len(delta)))
    draws = delta[indices].mean(axis=1)
    adjusted = delta - sizes
    residual = delta - rotations
    return dict(poems=len(a), entries=counts, repeat=groups, complete=len(delta),
                same=float(same.mean()), crossed=float(crossed.mean()),
                gain=float(delta.mean()), ci95=np.percentile(draws, [2.5,97.5]).tolist(),
                size_only=float(np.mean(sizes)), excess=float(adjusted.mean()),
                rotated=float(np.mean(rotations)), residual=float(residual.mean()),
                residual_ci95=np.percentile(residual[indices].mean(axis=1), [2.5,97.5]).tolist(),
                excess_ci95=np.percentile(adjusted[indices].mean(axis=1), [2.5,97.5]).tolist(),
                higher=int((delta > 1e-12).sum()), lower=int((delta < -1e-12).sum()),
                seed=SEED, draws=DRAWS)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path, sys.argv[1:])), sort_keys=True, indent=2))
