"""Project endpoint rates and exact ties from the saved SITW model predictions."""
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

FREEZE_SHA = "d006098e1ce8faae6d04381f70e4fc203c48a6db88c4060f597226efd0e6453f"
PLAN_SHA = "1393c77fd58e0be0634f2f29b2e3a5d14c72d52715dcde009b5545bbe2edf030"
SELECTION_SHA = "cca7804ee1f37a30e5c16b7f9b6cc022e32222c43ab3018f62a2b81f6aebd12a"
AXES = ("liking", "coherence", "creativity", "grammaticality")


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return result


def reject_nonfinite(_):
    raise ValueError("Nonfinite JSON number")


def pairs_within(rows):
    return [(a, b) for a, b in combinations(rows, 2)
            if a["prompt_type"] == b["prompt_type"]]


def ties(get, pairs):
    return sum(get(a) == get(b) for a, b in pairs)


def scope_pairs(get, all_pairs, within):
    return {"all_pairs_tied": ties(get, all_pairs),
            "within_prompt_pairs_tied": ties(get, within)}


def scale(get, rows, all_pairs, within, lower, upper):
    values = Counter(map(get, rows))
    tenth = Decimal(upper - lower) / 10
    return {
        "min_possible": lower,
        "max_possible": upper,
        "at_floor": values[lower],
        "at_ceiling": values[upper],
        "near_floor": sum(n for v, n in values.items() if v <= lower + tenth),
        "near_ceiling": sum(n for v, n in values.items() if v >= upper - tenth),
        "distinct_scores": len(values),
        **scope_pairs(get, all_pairs, within),
    }


def project(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != FREEZE_SHA:
        raise ValueError("Prediction freeze hash differs")
    freeze = json.loads(raw, object_pairs_hook=unique, parse_float=Decimal,
                        parse_constant=reject_nonfinite)
    rows = freeze["cases"]
    if (freeze["policy"], freeze["plan_sha256"], freeze["selection_sha256"]) != (
            "sitw_rated_prediction_freeze_v1", PLAN_SHA, SELECTION_SHA):
        raise ValueError("Prediction freeze provenance differs")
    if not len(rows) == len({r["ordinal"] for r in rows}) == len(
            {r["story_id"] for r in rows}) == 18:
        raise ValueError("Planned story membership differs")
    for row in rows:
        if (not row["prompt_type"] or type(row["words"]) is not int or row["words"] < 1
                or not all(type(row["direct"][axis]) is int and 1 <= row["direct"][axis] <= 7
                           for axis in AXES)):
            raise ValueError("Unexpected saved comparator prediction")
    matched = [row for row in rows if row["cwr"] is not None]
    if len(matched) != 17 or not all(
            type(row["cwr"]) in (int, Decimal) and 0 <= row["cwr"] <= 100
            for row in matched):
        raise ValueError("Unexpected CWR prediction coverage or scale")
    all_pairs = list(combinations(matched, 2))
    within = pairs_within(matched)
    return {
        "policy": "sitw_matched_prediction_scales_v1",
        "source": {"freeze_sha256": FREEZE_SHA, "plan_sha256": PLAN_SHA,
                   "selection_sha256": SELECTION_SHA},
        "planned_stories": len(rows),
        "direct_available_stories": len(rows),
        "cwr_available_stories": len(matched),
        "matched_stories": len(matched),
        "planned_all_pairs": len(rows) * (len(rows) - 1) // 2,
        "matched_all_pairs": len(all_pairs),
        "planned_within_prompt_pairs": len(pairs_within(rows)),
        "matched_within_prompt_pairs": len(within),
        "cwr_global": scale(lambda r: r["cwr"], matched, all_pairs, within, 0, 100),
        "direct": {axis: scale(lambda r: r["direct"][axis], matched, all_pairs, within, 1, 7)
                   for axis in AXES},
        "word_count": scope_pairs(lambda r: r["words"], all_pairs, within),
        "limitations": [
            "Endpoints and ties use predictions from the same available stories only. Near endpoints include the outer 10 percent of the scale.",
            "Pairs are unordered and share stories; the within-prompt subset is before reference filtering. It is not the 20-pair strict-reference liking analysis.",
            "CWR is global; direct provides ratings on distinct axes. Ties on differently spaced scales do not measure equivalent precision.",
            "Word count has no fixed endpoints. The selected, previously exposed development cohort is not independent confirmation.",
        ],
    }


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python sitw_matched_scales.py PREDICTION_FREEZE NEW_AGGREGATE")
    data = (json.dumps(project(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n").encode()
    with Path(sys.argv[2]).open("xb") as output:
        output.write(data)
    print(sha256(data).hexdigest())
