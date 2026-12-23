"""Measure evidence localization in retained CoheSentia readings, without human labels."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

PIN = "321e869038f6a07f3db0108e7cc2ab11476a5459a6b90c184673f10055fdd237"


def index(root, lane):
    runs = {}
    for p in (root / lane).glob("case-*/cwr/run.json"):
        raw = p.read_bytes()
        key = json.loads(raw)["configuration"]["artifact"]["sha256"]
        if key in runs:
            raise ValueError("Duplicate story")
        runs[key] = (root / "prepared-v1" / p.parents[1].name, raw, p.with_name("verdicts.jsonl"))
    return runs


def read(record, commitment, coverage):
    directory, manifest, path = record
    raw = path.read_bytes()
    commitment.update(sha256(manifest).digest())
    commitment.update(sha256(raw).digest())
    config = json.loads(manifest)["configuration"]
    sources = [(directory / name).read_bytes() for name in ("story.txt", "title.txt")]
    for source, meta in zip(sources, [config["artifact"], *config["contexts"]], strict=True):
        if sha256(source).hexdigest() != meta["sha256"] or len(source) != meta["bytes"]:
            raise ValueError("Changed source")
    rows = {}
    for line in raw.splitlines():
        item = json.loads(line)
        spans = set()
        for entry in item["evidence"]:
            quote = entry.get("exact_quote", "").encode()
            if not quote.strip() or {"summary", "quote"}.intersection(entry):
                coverage["untyped_or_summary"] += 1
                continue
            hits = []
            for sid, source in enumerate(sources):
                start = source.find(quote)
                while start >= 0:
                    hits.append((sid, start, start + len(quote)))
                    start = source.find(quote, start + 1)
            if len(hits) == 1:
                spans.add(hits[0])
                coverage["unique"] += 1
            else:
                coverage["ambiguous" if hits else "absent"] += 1
        rows[item["question_id"]] = item["verdict"], spans
    if len(rows) != 7 or len(raw.splitlines()) != 7:
        raise ValueError("Unexpected leaf count")
    return rows


def overlap(left, right):
    """Largest intersection / union for a single pair of source spans."""
    return max((max(0, min(b, d) - max(a, c)) / (max(b, d) - min(a, c))
                for (i, a, b), (j, c, d) in product(left, right) if i == j), default=0)


def main(first, repeat, output):
    a = index(first, "live-cohesentia-v1")
    b = index(repeat, "live-repeatability-v1")
    commitment = sha256()
    counts, coverage, transitions = defaultdict(Counter), Counter(), Counter()
    for story in sorted(b):
        x, y = (read(bank[story], commitment, coverage) for bank in (a, b))
        represented = set()
        for q, (state, left) in x.items():
            later, right = y[q]
            transitions[state + "->" + later] += 1
            key = state if state == later else "changed"
            row = counts[key]
            if key not in represented:
                row["stories"] += 1
                represented.add(key)
            row["pairs"] += 1
            if not left or not right:
                continue
            row["both_located"] += 1
            same = overlap(left, right)
            row["overlap"] += same > 0
            row["half_overlap"] += same >= 0.5
            row["common_exact_span"] += bool(left & right)
            row["identical_sets"] += left == right
            # Equal weight per focal question, irrespective of number of alternatives.
            controls = [overlap(left, spans) for other, (s, spans) in y.items()
                        if q != other and s == later and spans]
            if controls:
                row["with_control"] += 1
                row["matched_overlap"] += same > 0
                row["matched_half"] += same >= 0.5
                row["control_overlap_sum"] += sum(c > 0 for c in controls) / len(controls)
                row["control_half_sum"] += sum(c >= 0.5 for c in controls) / len(controls)
    previous = json.loads(Path(__file__).with_name("aggregate.json").read_bytes())
    if commitment.hexdigest() != PIN or transitions != previous["leaf_state_transitions"]:
        raise ValueError("Changed matched inputs or transitions")
    with output.open("x", encoding="utf8", newline="\n") as out:
        json.dump({"run_and_verdict_sha256": PIN, "stories": len(b), "entries": coverage,
                   "by_transition": counts}, out, sort_keys=True, indent=2)
        out.write("\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
