"""Count signs in retained source metrics and the matched pilot projection."""
import hashlib
import json
import math
from pathlib import Path
import sys

PINS = (
    "ec7a531a6a2800def60eb45065e1502c54f507077a39ae60ab033f8bb80b67f2",
    "f8e208944d3dabaa97cd9daeedfdf759c8d78bc3228f637c63258945a0abc619",
)


def load(path, expected):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("input hash does not match")
    return json.loads(raw)


def summarize(values, expected_count):
    if len(values) != expected_count or any(
        type(value) not in (int, float) or not math.isfinite(value)
        for value in values
    ):
        raise ValueError("unexpected or nonfinite values")
    return {"count": len(values), "negative": sum(value < 0 for value in values),
            "zero": sum(value == 0 for value in values)}


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: summarize.py SOURCE_METRICS SELECTED_PROJECTION")
    source, selected = (load(path, pin) for path, pin in zip(sys.argv[1:], PINS))
    whole = [row["stylistic_analysis"]["linguistic_metrics"]["lexical_diversity"]["MTLD"]
             for row in source]
    pilot = [row["metrics"]["mtld"] for row in selected["cases"]]
    print(json.dumps({"source_slm": summarize(whole, 122),
                      "synopsis_pilot": summarize(pilot, 12)}, sort_keys=True))


if __name__ == "__main__":
    main()
