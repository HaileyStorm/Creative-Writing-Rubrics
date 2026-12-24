"""Partition on photo connectivity; no use of rating fields."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys

PINS = {
    "AREL": "8bae9f9b01175f390215e652adf5d0dab30f7e2355f131cc0a5a76c589246798",
    "GLAC": "91492fd011b3ce2ad27dd7c0eb37e3c01168c50a3a95552271e727ea336ca4a1",
}
TEAMS = ("auto-gen", "human-edit")


def read(path, model):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != PINS[model]:
        raise ValueError("Unexpected evaluation file")
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))


def partition(paths):
    groups = []
    cases = {}
    for model, path in zip(PINS, paths, strict=True):
        roster = defaultdict(lambda: defaultdict(set))
        for r in read(path, model):
            s, w, t = r["story_id"], r["workerId"], r["team"]
            if not re.fullmatch(r"\d+(?:-\d+){4}", s) or not w or w in roster[s][t]:
                raise ValueError("Ambiguous panel")
            roster[s][t].add(w)
        for s, teams in roster.items():
            if len(teams) != 6 or any(len(ws) != 5 for ws in teams.values()):
                raise ValueError("Incomplete evaluation roster")
            cases[model, s] = len(teams[TEAMS[0]] & teams[TEAMS[1]])
            photos = set(s.split("-"))
            linked = [g for g in groups if photos & g]
            groups = [g for g in groups if g not in linked] + [photos.union(*linked)]

    def key(g):
        return sha256(("cwr-vist-v1:" + ",".join(sorted(g))).encode()).hexdigest()

    ids = {p: i for i, g in enumerate(sorted(groups, key=key)) for p in g}
    if len(groups) != 110 or len(ids) != 829:
        raise ValueError("Different photo inventory")
    allocation = {}
    for model, story in cases:
        group, = {ids[p] for p in story.split("-")}
        allocation[model, story] = group
    return allocation, cases


def summary(paths):
    allocation, cases = partition(paths)
    result = {}
    for label, dev in (("development", True), ("reserve", False)):
        panel = {k: v for k,v in allocation.items() if (v < 55) == dev}
        result[label] = dict(groups=len(set(panel.values())), cases=Counter(m for m,s in panel),
                             paired_readers=Counter(cases[k] for k in panel),
                             commitment=sha256(json.dumps(sorted((m,s,v) for (m,s),v in panel.items())).encode()).hexdigest())
    return result


if __name__ == "__main__":
    print(json.dumps(summary(sys.argv[1:]), indent=2, sort_keys=True))
