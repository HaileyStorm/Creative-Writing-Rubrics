"""Reproduce a post-hoc aggregate without exporting the individual texts."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def read_pinned(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected input bytes: {path.name}")
    return data


def load(path, digest):
    return json.loads(read_pinned(path, digest))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-dir", type=Path, required=True)
    parser.add_argument("--economy-run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.study_dir
    critiques = load(root / "critique-freeze.private.json", "d442fcdca14cdcdd7122e82271989afaa9d207f575265a4aea1cf16e6fce75e7")
    editors = load(root / "editor-freeze.private.json", "9693e6267c7699bcbd68dc63ad6f567c731486c788baa9f610ce0e8fdd7382fd")
    plan = load(root / "prepared-critiques-v1/plan.json", "0ee91b5684d9b97a0e29e3da9610b12a26e1b785df57629eeafef3882573c853")
    editor_plan = load(root / "prepared-editors-v1/plan.json", "01dbe0ecf014bf79741abd67d22bdcfc1510159203b517d8b177c0abbd756903")
    mapping = load(root / "prepared-editors-v1/private-arm-map.json", editor_plan["arm_map_sha256"])
    cases = {row["case"]: row for row in plan["cases"]}
    labels = {row["case"]: row["cwr_label"] for row in mapping["mapping"]}
    feedback = {(row["case"], row["arm"]): row["feedback"] for row in critiques["rows"]}
    revisions = {(row["case"], row["arm"]): row["revision"] for row in editors["rows"]}
    if set(cases) != {1, 2, 3, 4} or set(labels) != set(cases) or len(feedback) != 8 or len(revisions) != 8:
        raise ValueError("Unexpected study membership")
    counts = Counter()
    verdicts = Counter()
    for case, spec in cases.items():
        original = read_pinned(root / f"prepared-critiques-v1/case-{case:02d}-original.txt", spec["source_story_sha256"])
        file = args.economy_run / f"case-{spec['source_ordinal']:03d}" / "cwr/verdicts.jsonl"
        raw = read_pinned(file, spec["original_verdicts_sha256"])
        rows = [json.loads(line) for line in raw.splitlines()]
        if len(rows) != 7 or any(r["verdict"] not in {"YES", "NO", "NOT_APPLICABLE"} for r in rows):
            raise ValueError("Unexpected prior verdict set")
        for arm in ("cwr_informed", "generic"):
            text = feedback[(case, arm)].strip().lower()
            if text.startswith("no change is"):
                code = "explicit_no_change"
            elif "one useful change" in text or "one useful trim" in text:
                code = "explicit_change_suggestion"
            else:
                code = "other_unclassified"
            cwr_label = labels[case]
            label = cwr_label if arm == "cwr_informed" else {"A": "B", "B": "A"}[cwr_label]
            changed = revisions[(case, label)].encode("utf-8") != original
            counts[(arm, code, "changed" if changed else "unchanged")] += 1
            if arm == "cwr_informed":
                n = sum(r["verdict"] == "NO" for r in rows)
                verdicts[("changed" if changed else "unchanged", n)] += 1
    result = {
        "analysis": "posthoc_literal_feedback_and_editor_changes_v1",
        "cases": len(cases),
        "rows": [{"arm": a, "feedback_code": c, "editor_output": e, "count": n} for (a, c, e), n in sorted(counts.items())],
        "cwr_cases_by_editor_output_and_prior_no_count": [{"editor_output": e, "prior_no_count": n, "cases": k} for (e, n), k in sorted(verdicts.items())],
        "limitations": ["post-hoc literal coding", "four outcome-selected synthetic cases", "not a human quality evaluation", "unchanged output was permitted"],
    }
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, ensure_ascii=False, indent=2, sort_keys=True)
        out.write("\n")


if __name__ == "__main__":
    main()
