"""Recreate the public SNaC display-scope report from the pinned aggregate."""

import argparse
import hashlib
import json
from pathlib import Path


SOURCE_SHA256 = "cbf652feb26e467cafe7cd02c43c1a1d312e68f18c59a6c466a9949bd487cd34"
ANALYZER_SHA256 = "fe810bad414a8a705a06f974c90a01284ca4a17cdd5c4a09196a8282583376f9"
MODES = {
    "highlight_only": "Highlights only",
    "highlight_else_full_segment": "Highlights, otherwise whole segment",
    "full_segment": "Whole segment",
}
DISPOSITIONS = {
    "eligible_locatable_mark": "Relevant released mark located",
    "no_relevant_released_mark": "No relevant released mark",
    "relevant_mark_unlocatable": "Relevant mark missing or ambiguous in segment",
}
DISPLAY_FIELDS = (
    "segments", "characters_shown", "characters_available",
    "pooled_character_fraction_shown", "segments_with_any_text_shown",
    "segments_with_whole_text_shown",
)


def select(obj, fields):
    return {key: obj[key] for key in fields}


def project(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Source aggregate SHA-256 mismatch")
    data = json.loads(raw)
    if data["analyzer_sha256"] != ANALYZER_SHA256:
        raise ValueError("Analyzer SHA-256 mismatch")
    return {
        "policy": data["policy"],
        "source_aggregate_sha256": SOURCE_SHA256,
        "source_analyzer_sha256": ANALYZER_SHA256,
        **select(data, ("planned_segments", "eligible_segments")),
        "all_segment_dispositions": {
            key: select(data["all_segment_dispositions"][key], (
                "segments", "usable_highlight", "no_usable_highlight_would_fallback",
            ))
            for key in DISPOSITIONS
        },
        "eligible_comparison": {
            key: select(data["eligible_comparison"][key], (
                *DISPLAY_FIELDS, "mean_segment_fraction_shown",
                "mean_segment_marked_character_recall", "marked_characters_shown",
                "marked_characters_available", "pooled_marked_character_recall",
            ))
            for key in MODES
        },
        "all_segments_display_scope": {
            key: select(data["all_segments_display_scope"][key], DISPLAY_FIELDS)
            for key in MODES
        },
        "paired_on_eligible": {
            key: {
                "marked_recall": select(data["paired_on_eligible"][key]["marked_recall"],
                                        ("higher", "lower", "same")),
                "review_span_size": select(data["paired_on_eligible"][key]["review_span_size"],
                                           ("less", "more", "same")),
            }
            for key in ("fallback_minus_highlight", "fallback_minus_whole")
        },
    }


def report(data):
    eligible = data["eligible_comparison"]
    all_scope = data["all_segments_display_scope"]
    dispositions = data["all_segment_dispositions"]
    n, total = data["eligible_segments"], data["planned_segments"]
    a, b, c = MODES
    against_highlight = data["paired_on_eligible"]["fallback_minus_highlight"]["marked_recall"]
    against_whole = data["paired_on_eligible"]["fallback_minus_whole"]
    fired = sum(row["no_usable_highlight_would_fallback"] for row in dispositions.values())
    if (sum(row["segments"] for row in dispositions.values()) != total
            or dispositions["eligible_locatable_mark"]["segments"] != n
            or any(all_scope[key]["segments"] != total or eligible[key]["segments"] != n
                   for key in MODES)
            or any(row["usable_highlight"] + row["no_usable_highlight_would_fallback"]
                   != row["segments"] for row in dispositions.values())
            or all_scope[a]["segments_with_any_text_shown"] + fired != total
            or all_scope[a]["segments_with_whole_text_shown"] + fired
            != all_scope[b]["segments_with_whole_text_shown"]
            or any(sum(row.values()) != n for row in (*against_whole.values(), against_highlight))):
        raise ValueError("Public denominator or branch-count mismatch")
    for row in (*eligible.values(), *all_scope.values()):
        if row["characters_shown"] / row["characters_available"] != row["pooled_character_fraction_shown"]:
            raise ValueError("Pooled display fraction mismatch")
        if ("marked_characters_shown" in row
                and row["marked_characters_shown"] / row["marked_characters_available"]
                != row["pooled_marked_character_recall"]):
            raise ValueError("Pooled marked fraction mismatch")

    lines = [
        "# SNaC: Review scope when no highlight is usable",
        "",
        f"Showing the whole segment when no usable highlight was available raised mean released-mark recall from "
        f"{eligible[a]['mean_segment_marked_character_recall']:.2%} to "
        f"{eligible[b]['mean_segment_marked_character_recall']:.2%} across the same {n} eligible segments. "
        f"It still missed some released marks on {against_whole['marked_recall']['lower']} segments with usable "
        "highlights. Keep a **Review whole segment** option available even when highlights are shown.",
        "",
        f"| Display | Mean marked recall ({n} eligible) | Mean text shown ({n} eligible) | Pooled text shown (all {total}) | Characters shown (all {total}) |",
        "|---|---:|---:|---:|---:|",
    ]
    for key, label in MODES.items():
        mark, scope = eligible[key], all_scope[key]
        lines.append(
            f"| {label} | {mark['mean_segment_marked_character_recall']:.2%} "
            f"| {mark['mean_segment_fraction_shown']:.2%} | {scope['pooled_character_fraction_shown']:.2%} "
            f"| {scope['characters_shown']:,} / {scope['characters_available']:,} |"
        )
    lines += [
        "",
        "The mean columns weight segments equally. The pooled column weights Unicode code points equally; "
        "overlapping highlights count once. Whole-segment display has 100% marked recall by construction.",
        "",
        f"Fallback improved marked recall on {against_highlight['higher']} eligible segments and tied on "
        f"{against_highlight['same']} versus highlights only. It showed less text on "
        f"{against_whole['review_span_size']['less']} eligible segments than always showing the whole segment. "
        f"The fallback branch fired on {fired} of {total}; one usable highlight already covered a whole segment, "
        f"so fallback mode displayed the whole segment on {all_scope[b]['segments_with_whole_text_shown']}.",
        "",
        "| Reference disposition | Segments | Usable highlight | Fallback triggered |",
        "|---|---:|---:|---:|",
    ]
    for key, label in DISPOSITIONS.items():
        row = dispositions[key]
        lines.append(f"| {label} | {row['segments']} | {row['usable_highlight']} | {row['no_usable_highlight_would_fallback']} |")
    lines += [
        "",
        "A usable highlight is the union of exact, uniquely located CWR quotations on judgments of NO. "
        "If that union is empty, show **No usable highlight. Review this segment.** "
        "An exact location does not verify an error; no usable quote does not imply a clean segment.",
        "",
        f"This retrospective pilot reused already graded SNaC segments. Only {n} of {total} were eligible "
        "for recall, below the original 18-segment minimum. Released marks are incomplete; the other seven "
        "contribute only to display scope. Characters shown estimate how much text a person could be asked "
        "to review. No review time, effort, comprehension, detection quality, or new human validation was measured.",
        "",
        "Reproduce both public files from the pinned aggregate with "
        "`python -B reproduce.py --source <aggregate-v1.json> --check`. "
        "The projection reads no segment text, individual predictions, or references.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    public = project(args.source)
    outputs = {
        "aggregate.json": (json.dumps(public, indent=2, sort_keys=True) + "\n").encode("utf-8"),
        "README.md": report(public).encode("utf-8"),
    }
    for name, raw in outputs.items():
        path = Path(__file__).resolve().parent / name
        if args.write:
            with path.open("xb") as handle:
                handle.write(raw)
        elif path.read_bytes() != raw:
            raise SystemExit(f"Public output mismatch: {name}")
        print(f"{hashlib.sha256(raw).hexdigest()}  {name}")


if __name__ == "__main__":
    main()
