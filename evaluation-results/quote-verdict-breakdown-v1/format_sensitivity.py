"""Classify public quotation matches under explicitly relaxed string comparisons."""
import collections
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
study = root / "evaluation-results/the-part-that-arrives-first-repeatability"
raw = (study / "source.md").read_bytes()
source_sha = hashlib.sha256(raw).hexdigest()
source = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")

def whitespace(value):
    return re.sub(r"\s+", " ", value).strip()

def normalized(value):
    value = unicodedata.normalize("NFKC", value)
    value = value.translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "-"}))
    return whitespace(value)

space_source, normalized_source = whitespace(source), normalized(source)
output = {"source_sha256": source_sha, "unicode_version": unicodedata.unidata_version, "arms": {},
          "limitations": ["Whitespace collapsing can merge line and paragraph boundaries.",
                          "NFKC and punctuation folding can alter distinctions; a normalized match is not verbatim.",
                          "Neither a match nor a nonmatch establishes factual support or verdict correctness.",
                          "Five runs per arm share one story and criteria; these are not independent examples."]}
published = json.loads((study / "results/summary.json").read_bytes())
if published["source_sha256"] != source_sha:
    raise ValueError("Published summary source differs")
for arm in ("hbq_batched_24", "hbq_single_batch"):
    base = study / "results" / arm
    provenance = json.loads((base / "provenance.json").read_bytes())
    if provenance["source_sha256"] != source_sha:
        raise ValueError("Source differs")
    quote_counts, verdict_counts, inputs = collections.Counter(), collections.Counter(), {}
    for run in provenance["runs"]:
        name = run["run_id"] + "-verdicts.jsonl"
        verdict_bytes = (base / name).read_bytes()
        inputs[name] = hashlib.sha256(verdict_bytes).hexdigest()
        if inputs[name] != run["verdicts_sha256"]:
            raise ValueError("Verdict bytes differ")
        rows = [json.loads(line) for line in verdict_bytes.decode("utf-8").splitlines()]
        if len(rows) != 178 or len({r["question_id"] for r in rows}) != 178:
            raise ValueError("Criterion inventory differs")
        for row in rows:
            levels = []
            for item in row.get("evidence", []):
                quote = item.get("quote")
                if not isinstance(quote, str) or not quote.strip():
                    raise ValueError("Blank quotation")
                category = ("exact" if quote in source else
                            "whitespace_only" if whitespace(quote) in space_source else
                            "nfkc_punctuation" if normalized(quote) in normalized_source else "unmatched")
                quote_counts[category] += 1
                levels.append(category)
            if row["verdict"] in ("YES", "NO"):
                category = next((x for x in ("exact", "whitespace_only", "nfkc_punctuation") if x in levels),
                                "unmatched" if levels else "no_quotation")
                verdict_counts[category] += 1
    prior = published["arms"][arm]["evidence_quote_exact_match"]
    if quote_counts["exact"] != prior["exact"] or sum(quote_counts.values()) != prior["total"]:
        raise ValueError("Published exact-match totals differ")
    output["arms"][arm] = {"quotation_categories": dict(sorted(quote_counts.items())),
                           "yes_no_verdict_categories": dict(sorted(verdict_counts.items())),
                           "verdict_input_sha256": inputs}
sys.stdout.buffer.write((json.dumps(output, sort_keys=True, indent=2) + "\n").encode("utf-8"))
