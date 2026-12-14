"""Project two pinned matched-case analyses to aggregate comparison counts."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

PINS = (
    "f4ad43f31d5db3d2293d67d365a2425c36eb07e7ac8e195f97c3ebc07326fa77",
    "aa8b9ee3d327658a1cad22c50e0be29245b1f9dd221fe0e05cecda092435b7af",
    "0ff4b57c686c1bfe35f0e55dbd0b358ffb76510fc2cd3b22d12c21bb3cb54aca",
    "84ef7472b3a6b687d82f91074ee3f5078cdcd0b7a568638afc9c88a690b3f99d",
)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs=4, type=Path, help="old analysis, old freeze, clarity analysis, clarity freeze")
    args = p.parse_args()
    values = []
    for path, expected in zip(args.files, PINS, strict=True):
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != expected:
            raise ValueError("Private input differs from its recorded commitment")
        values.append(json.loads(raw))
    old, old_freeze, new, new_freeze = values
    old_cases = old_freeze["cases"]
    new_cases = new_freeze["cases"]
    left = {x["source_id"]: x["five_sentence_text_sha256"] for x in old_cases}
    right = {x["source_id"]: x["story_sha256"] for x in new_cases}
    old_pairs = old["axes"]["clarity"]["pairs"]["all"]
    if not (len(left) == len(old_cases) == len(right) == len(new_cases) == 12 and left == right
            and old["prediction_freeze_sha256"] == PINS[1]
            and new["prediction_freeze_sha256"] == PINS[3]
            and old["inputs_sha256"]["reference"] == new["reference_sha256"]
            and old["inputs_sha256"]["selection"] == new["selection_sha256"]
            and old_pairs["planned"] == new["pair_counts"]["planned"] == 66
            and old_pairs["reference_tie"] == new["pair_counts"]["reference_ties"] == 1
            and old_pairs["common"] == new["pair_counts"]["common_strict_pairs"] == 65):
        raise ValueError("Selections, source bindings or common pair coverage differ")
    scores = {
        "full_cwr": old_pairs["pair_credit"]["cwr"]["exact"],
        "direct_judge": old_pairs["pair_credit"]["direct"]["exact"],
        "word_count": old_pairs["pair_credit"]["words"]["exact"],
        "seven_leaf_canonical": new["methods"]["canonical_exact"]["credit_fraction"],
        "seven_leaf_confidence_heuristic": new["methods"]["confidence_probability"]["credit_fraction"],
    }
    out = {"policy": "shared_character_matched_clarity_aggregate_v1", "cases": 12,
           "planned_pairs": 66, "reference_ties": 1, "common_strict_pairs": 65,
           "half_credit_agreement": scores,
           "heuristic_minus_direct": str(Fraction(scores["seven_leaf_confidence_heuristic"]) - Fraction(scores["direct_judge"])),
           "heuristic_minus_seven_leaf_canonical": str(Fraction(scores["seven_leaf_confidence_heuristic"]) - Fraction(scores["seven_leaf_canonical"]))}
    print(json.dumps(out, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
