"""Recombine existing scores, never treating combinations as new readings."""
import json
from pathlib import Path
import sys

from transitions import compare_repeat_methods, poetry, stories


def check(panels, readers, bounds, baseline):
    report = compare_repeat_methods(*panels, readers, score_bounds=bounds, cross_readings=True)
    if report["common_items"] != len(readers):
        raise ValueError("Missing scores")
    return {name: item["common"]["cross_readings"] for name, item in report["methods"].items()}


if __name__ == "__main__":
    first, repeat, poems = map(Path, sys.argv[1:])
    print(json.dumps(dict(stories=check(*stories(first, repeat)), imagery=check(*poetry(poems))),
                     indent=2, sort_keys=True))
