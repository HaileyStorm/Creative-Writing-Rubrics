"""Retrospective sensory-word comparison for located imagery highlights."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
from itertools import combinations
import json
from pathlib import Path
import runpy

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "hbq-poetry-perceptual-strength-20261223"
ANALYSIS = "31cbc8121d122fe57de5ec6a063db053986d6646e927991d9708fe820a23ab34"
if sha256((BASE / "analyze.py").read_bytes()).hexdigest() != ANALYSIS:
    raise ValueError("Lexical baseline differs")
lex = runpy.run_path(str(BASE / "analyze.py"))
checked = lex["checked"]
checked(HERE / "image_components.py", lex["INDEX"])
import image_components as im


def measure(rows, methods):
    kept = [r for r in rows if all(r[k] is not None for k in methods)]
    n = len(kept)
    pairs = [(a, b) if kept[a]["reader"] > kept[b]["reader"] else (b, a)
             for a, b in combinations(range(n), 2) if kept[a]["reader"] != kept[b]["reader"]]
    result = dict(n=n, strict=len(pairs), reader_ties=n*(n-1)//2-len(pairs))
    if not pairs:
        return result
    signs = np.array([[int(kept[a][k] > kept[b][k])-int(kept[a][k] < kept[b][k])
                       for a, b in pairs] for k in methods])
    rng = np.random.default_rng(20261223)
    counts = rng.multinomial(n, np.full(n, 1/n), 4000)
    i, j = np.array(pairs).T
    weights = counts[:, i] * counts[:, j]
    total = weights.sum(axis=1)
    ok = total > 0
    draws = .5 + .5 * (weights[ok] @ signs.T) / total[ok, None]
    result["undefined"] = int(sum(~ok))
    for pos, (name, s) in enumerate(zip(methods, signs)):
        result[name] = dict(credit=float(.5+.5*s.mean()), agree=int(sum(s>0)),
                            oppose=int(sum(s<0)), ties=int(sum(s==0)))
        if pos:
            result[name]["highlight_minus"] = float((signs[0]-s).mean()/2)
            result[name]["ci95"] = np.percentile(draws[:, 0]-draws[:, pos], [2.5, 97.5]).tolist()
    return result


def analyze(args, source, norms, frozen):
    name, lane, size, _, pin, _, field = source
    root = (args.live if field else args.studies) / name
    version = 2 if size == 25 else 1
    prepared = (args.live/name if size == 27 else root) / f"prepared-v{version}"
    pred = json.loads(checked(root / f"predictions-v{version}.private.json", pin))
    rows = im.panel(args, source)
    counts = Counter()
    for row, x, original in zip(rows, pred["rows"], frozen, strict=True):
        case = f"case-{x['ordinal']:03d}"
        path = prepared/case/("poem.txt" if size == 10 else "story.txt")
        text = checked(path, x["story_sha256"]).decode("utf8")
        live = args.live/name/lane/case
        if field:
            vpin = x["cwr"]["verdicts_sha256"]
        else:
            marker = json.loads(checked(live/"cwr.admitted.json", x["cwr"]["admission_sha256"]))
            vpin = marker["seal"]["verdicts_sha256"]
        raw = checked(live/"cwr/verdicts.jsonl", vpin)
        entries = {v["question_id"].split(".")[-1]: v["evidence"]
                   for v in map(json.loads, raw.splitlines())}
        tokens = list(lex["TOKEN"].finditer(text.replace("’", "'")))
        values = {i: norms[m.group().casefold()] for i, m in enumerate(tokens)
                  if m.group().casefold() in norms}
        def mean(keys):
            hits = values.keys() & keys
            return sum((values[i] for i in hits), F())/len(hits) if hits else None
        if mean(set(values)) != original["perceptual"] or len(tokens) != original["tokens"]:
            raise ValueError("Whole poem mismatch")
        selected = []
        for leaf in im.LEAVES:
            indices = set()
            for e in entries[leaf]:
                q = e.get("exact_quote", "")
                if not q.strip() or {"quote", "summary"}.intersection(e):
                    counts["not_typed"] += 1
                    continue
                start = text.find(q)
                if start < 0 or start != text.rfind(q):
                    counts["absent" if start < 0 else "ambiguous"] += 1
                    continue
                counts["located"] += 1
                indices.update(i for i, m in enumerate(tokens)
                               if start <= m.start() and m.end() <= start+len(q))
            selected.append(indices)
        a, b = selected
        union = a | b
        if row["states"] == ("YES", "YES"):
            counts["both_yes"] += 1
            counts["both_located"] += bool(a and b)
            counts["shared_token"] += bool(a & b)
            counts["half_shared"] += bool(union and 2*len(a & b) >= len(union))
        counts["highlight_matched"] += len(values.keys() & union)
        counts["highlight_tokens"] += len(union)
        row.update(highlight=mean(union), whole=original["perceptual"],
                   outside=mean(values.keys()-union))
        if row["highlight"] is not None and row["outside"] is not None:
            counts["stronger_inside"] += row["highlight"] > row["outside"]
    return dict(planned=size, evidence=counts,
                matched=measure(rows, ["highlight", "whole", "canonical", "direct", "words"]),
                complement=measure(rows, ["highlight", "outside", "whole"]))


def main():
    parser = argparse.ArgumentParser()
    for key in ("live", "studies", "norms", "output"):
        parser.add_argument("--"+key, required=True, type=Path)
    args = parser.parse_args()
    table = csv.DictReader(io.StringIO(checked(args.norms, lex["LEXICON"]).decode("utf-8-sig")))
    norms = {r["Word"].casefold(): F(r["Minkowski3.perceptual"]) for r in table}
    frozen = lex["predictions"](args, im.SOURCES)
    commitments = json.loads((BASE/"freeze.json").read_bytes())
    if {k:lex["describe"](v) for k,v in frozen.items()} != commitments["panels"]:
        raise ValueError("Baseline commitments differ")
    result = {s[0]:analyze(args, s, norms, frozen[s[0]]) for s in im.SOURCES}
    with args.output.open("xb") as f:
        f.write(lex["canonical"](dict(panels=result, norms=lex["LEXICON"], analysis=ANALYSIS,
                                      source_index=lex["INDEX"], numpy=np.__version__)))


if __name__ == "__main__":
    main()
