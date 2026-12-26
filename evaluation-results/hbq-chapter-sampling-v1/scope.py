"""Compare public whole-work and chapter changes on identical question IDs."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

from analyze import ALL, ROOT

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.chapter_sensitivity import compare_scope_verdicts

PINS = {
    "original": "2bd911605936b53d43c48e6c5da8100073caf7d1bd04d7c1fdde1bdfa11829fb",
    "rewrite": "82cd7b7b7bdf0377311bf79ab7a6f9845bffbcad412dc3808853092ae3b8f37a",
}


def read(name):
    raw = (ROOT.parent/"verdicts"/(name+".jsonl")).read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError("Unexpected verdict file")
    banks = defaultdict(dict)
    for line in raw.splitlines():
        row = json.loads(line)
        bank = banks[row["scope"]]
        key = row["question_id"]
        if key in bank:
            raise ValueError("Duplicate verdict")
        bank[key] = row["verdict"]
    whole = banks.pop("whole_work")
    if len(whole) != 239 or {k:len(v) for k,v in banks.items()} != {f"chapter_{n}":228 for n in ALL}:
        raise ValueError("Incomplete scope")
    return whole, banks


def summarize(report):
    def counts(values):
        values = list(values)
        return dict(to_yes=values.count(1), to_no=values.count(-1), net=sum(values))

    joint = Counter()
    rows = report["changes"].values()
    for r in rows:
        net = sum(r["chapters"].values())
        local = "more_yes" if net > 0 else "more_no" if net < 0 else "level"
        global_change = {1:"to_yes", -1:"to_no", 0:"unchanged"}[r["whole"]]
        joint[global_change+"_"+local] += 1
    return dict(whole=counts(r["whole"] for r in rows),
                local={c: counts(r["chapters"][c] for r in rows) for c in report["chapters"]},
                changed_questions=len(report["changes"]), joint_changed=joint)


def analyze():
    output = {}
    (a, x), (b, y) = [read(name) for name in PINS]
    for label, prefixes in (("all", ("",)), ("core_craft", ("core.", "craft."))):
        def keep(bank):
            return {q:v for q,v in bank.items() if q.startswith(prefixes)}

        report = compare_scope_verdicts(keep(a), keep(b),
            original_chapters={k:keep(v) for k,v in x.items()},
            revision_chapters={k:keep(v) for k,v in y.items()})
        output[label] = summarize(report)
        if label == "core_craft":
            del report["changes"]
        output[label].update(report)
    return output


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, sort_keys=True))
