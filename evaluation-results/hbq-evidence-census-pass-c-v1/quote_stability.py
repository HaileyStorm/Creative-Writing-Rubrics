"""Compare literal support locations across four retained LAMP readings."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from census import Inputs, digest, require
from judgment_stability import join, LABELS, CONTRASTS

INDEX = "99688368c589c183e8e6438ac03a0ea924cb24da25e2cc4f0e6bfc6b555539d2"


def locate(text, row):
    quotes = {e["exact_quote"] for e in row["evidence"] if e.get("exact_quote")}
    spans = set()
    for quote in quotes:
        start = text.find(quote)
        if start >= 0 and text.find(quote, start + 1) < 0:
            spans.add((start, start + len(quote), quote))
    return row["verdict"], quotes, spans


def readings(ledger, root):
    slots = ledger["slots"]
    expected = join(slots)
    require(digest(ledger["artifacts"]) == INDEX, "Different artifact inventory")
    paths = {a["source_sha256"]: a["source_locator"] for a in ledger["artifacts"]}
    inputs = Inputs(root)
    parents = {x["original_ordinal"] for x in slots if x["scope"] == "repeat"}
    texts = {}
    banks = defaultdict(dict)
    for slot in slots:
        if not slot["accepted"] or (slot["scope"] == "main" and slot["ordinal"] not in parents):
            continue
        source = slot["source_sha256"]
        if source not in texts:
            texts[source] = inputs.raw(paths[source], source).decode("utf-8")
        lineage = slot["lineage"]
        receipt = lineage["terminal_sha256"]
        rows = inputs.read(paths[receipt], receipt)["verdicts"]
        require(digest(rows) == lineage["normalized_verdicts_sha256"], "Different evidence")
        for row in rows:
            key = slot["group_sha256"], slot["sample_sha256"], row["question_id"]
            label = slot["endpoint"] + "_" + slot["scope"]
            banks[key][label] = locate(texts[source], row)
    matched = [(g, q, [bank[k] for k in LABELS])
               for (g, _, q), bank in banks.items() if set(bank) == set(LABELS)]
    require(Counter((g, q, tuple(x[0] for x in bank)) for g, q, bank in matched)
            == Counter(expected), "Reading join differs")
    return matched


def category(bank):
    a, b, c, d = (r[0] for r in bank)
    if a != b or c != d:
        return "changed"
    if a == c:
        return "stable_same_" + a
    return "stable_opposed" if {a, c} == {"YES", "NO"} else "stable_other_disagreement"


def compare(left, right, minimum):
    if not left[1] or not right[1]:
        return "missing_quote"
    if not left[2] or not right[2]:
        return "unlocated"
    for a, b, quote in left[2]:
        for c, d, _ in right[2]:
            if max(a, c) >= min(b, d):
                continue
            common = quote[max(a, c) - a:min(b, d) - a]
            if sum(ch.isalnum() for ch in common) >= minimum:
                return "overlap"
    return "disjoint"


def report(rows, minimum):
    out = defaultdict(Counter)
    for _, _, bank in rows:
        counts = out[category(bank)]
        counts["n"] += 1
        relations = [compare(bank[i], bank[j], minimum) for i, j in CONTRASTS]
        for name, relation in zip(("grok", "sol", "first", "repeat"), relations):
            counts[name + "_" + relation] += 1
        if all(x in ("overlap", "disjoint") for x in relations):
            counts["all_located"] += 1
            counts["cross_disjoint_cycles_" + str(relations[2:].count("disjoint"))] += 1
    return out


def summarize(rows):
    result = {"any_character": report(rows, 0), "five_alphanumeric": report(rows, 5)}
    omitted = []
    for group in sorted({g for g, _, _ in rows}):
        counts = report([row for row in rows if row[0] != group], 0)
        fractions = {}
        for key in ("stable_opposed", "stable_same_NO", "stable_same_YES"):
            fractions[key] = counts[key]["cross_disjoint_cycles_2"] / counts[key]["all_located"]
        omitted.append(fractions)
    result["both_disjoint_omit_one_group_range"] = {
        k: [min(r[k] for r in omitted), max(r[k] for r in omitted)] for k in omitted[0]
    }
    return result


if __name__ == "__main__":
    ledger = json.loads(Path(sys.argv[1]).read_bytes())
    print(json.dumps(summarize(readings(ledger, Path(sys.argv[2]))), indent=2, sort_keys=True))
