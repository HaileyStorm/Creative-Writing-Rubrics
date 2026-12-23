"""Recount public projections. Does not authenticate private receipts."""
import json
from pathlib import Path

from design import canonical, digest, packets, plan


def analyze(data):
    if data["plan"] != digest(canonical(plan())):
        raise ValueError("Changed design")
    scores = {}
    quotes = {}
    for row, (spec, _, poem) in zip(data["rows"], packets(), strict=True):
        if row["slot"] != spec["slot"] or row["prompt_sha256"] != spec["prompt_sha256"]:
            raise ValueError("Changed order or identity")
        b, f, i, arm = row["slot"]
        value = row["result"]
        q = value["quote"]
        cell = scores.setdefault((b, f, i), {})
        if arm == "old":
            level = value["level"]
            if type(level) is not int or not 0 <= level <= 4:
                raise ValueError("Invalid grade")
            if level == 0:
                if q is not None:
                    raise ValueError("Unexpected quote")
                hit = False
            else:
                if not q or poem.count(q) != 1:
                    raise ValueError("Missing or ambiguous quote")
                start = poem.index(q)
                line = poem.splitlines()[2]
                left = poem.index(line)
                hit = start < left + len(line) and start + len(q) > left
            quotes[b, f, i] = hit
            cell["old"] = level
        else:
            if q != poem.splitlines()[2]:
                raise ValueError("Wrong target")
            for key in ("vivid", "role"):
                if type(value[key]) is not int or value[key] not in range(4):
                    raise ValueError("Invalid axis")
                cell[key] = value[key]

    def delta(b, k, axis):
        match = scores[b, k, k]
        cross = scores[b, 1-k, k] if axis == "line" else scores[b, k, 1-k]
        return {key: match[key]-cross[key] for key in ("old", "vivid", "role")}

    diffs = {axis: [delta(b, k, axis) for b in range(2) for k in range(2)]
             for axis in ("line", "context")}
    counts = {}
    for label, intended in (("intended", True), ("crossed", False)):
        cells = [k for k in scores if (k[1] == k[2]) == intended]
        counts[label] = dict(
            old_grade_two=sum(scores[k]["old"] == 2 for k in cells),
            old_quote_overlaps_target=sum(quotes[k] for k in cells),
            split_vivid_minor=sum(scores[k]["vivid"] >= 2 and scores[k]["role"] <= 1 for k in cells))
    screen = (sum(x["role"] > 0 for x in diffs["line"]) >= 3
              and all(abs(x["vivid"]) <= 1 for x in diffs["line"])
              and counts["crossed"]["split_vivid_minor"] >= 2
              and counts["intended"]["split_vivid_minor"] == 0)
    return dict(differences=diffs, counts=counts, split_screen=screen)


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("results.json").read_bytes())
    print(json.dumps(analyze(data), indent=2))
