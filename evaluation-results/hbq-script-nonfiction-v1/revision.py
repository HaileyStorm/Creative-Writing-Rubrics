"""Retrospective repeat dispositions, oriented from base to edit."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from analyze import decode

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"src"))
from hbqrs.revision_verdicts import compare_revision_verdicts


def analyze():
    raw = (HERE/"results.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != "4264a3a9272b6c6d3d6c2b11986fa794cf17a590c1320b43bf031f27a0a382a0":
        raise ValueError("Projection changed")
    panel, spec = decode(json.loads(raw))
    out = {}
    for form, bank in spec["questions"].items():
        out[form] = {}
        for arm in ("registry", "audit"):
            groups = {}
            for n, kind in enumerate(spec["intent"][form]):
                def read(t, v):
                    packet = panel[t,form,n,v,arm]
                    return {q["id"]:packet[f"q{j}"]["state"] for j,q in enumerate(bank,1)}

                result = compare_revision_verdicts(
                    read(0,0), read(0,1), original_repeat=read(1,0), revision_repeat=read(1,1))
                bucket = groups.setdefault(kind, {"target":Counter(), "other":Counter(), "changes":[]})
                for key, ids in result.items():
                    if key in ("policy","planned"):
                        continue
                    for question in ids:
                        bucket["target" if question==bank[0]["id"] else "other"][key] += 1
                        if key in ("new_failure","repaired","disputed"):
                            bucket["changes"].append([n,question,key])
            out[form][arm] = groups
    return out


if __name__=="__main__":
    print(json.dumps(analyze(), indent=2, sort_keys=True))
