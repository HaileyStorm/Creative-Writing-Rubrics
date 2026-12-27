"""Freeze item membership and directional controls before opening any responses."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

PIN = "5d3b89203adf4b275890a3dbfd8b96bc12eb2a6e1a5d222669b30f024837964d"
FEATURES = ("ink_height","ink_pixels","ink_width")


def digest(x):
    return sha256(json.dumps(x,sort_keys=True,indent=2).encode()+b"\n").hexdigest()


def design(rows):
    if digest(rows)!=PIN:
        raise ValueError("Different graphic inventory")
    if len({r["gray"] for r in rows})!=40 or [r["item"] for r in rows]!=list(range(1,41)):
        raise ValueError("Repeated graphic or missing item")
    rosters = {"development":[], "reserve":[]}
    for block in (rows[:20],rows[20:]):
        order = sorted(block,key=lambda r:sha256(("beauty-v1:"+r["gray"]).encode()).digest())
        for name,part in (("development",order[:10]),("reserve",order[10:])):
            rosters[name].append(sorted(r["item"] for r in part))
    return rosters


def summarize(rows):
    roster = design(rows)
    def compare(a,b,k):
        x,y = rows[a-1][k],rows[b-1][k]
        return (x>y)-(x<y)
    panels = {}
    for group,ids in zip(("high","low"),roster["development"],strict=True):
        pairs = list(combinations(ids,2))
        orders = {k:[compare(a,b,k) for a,b in pairs] for k in FEATURES}
        panels[group] = dict(pairs=len(pairs),ties={k:v.count(0) for k,v in orders.items()},
                             orders_sha256=digest(orders),
                             height_ink_opposed=sum(x*y<0 for x,y in zip(
                                 orders["ink_height"],orders["ink_pixels"],strict=True)))
    return dict(inventory_sha256=PIN,roster=roster,development=panels,
                graphic_size=rows[0]["size"],distinct_sizes=len({tuple(r["size"]) for r in rows}))


if __name__=="__main__":
    print(json.dumps(summarize(json.loads(Path(sys.argv[1]).read_bytes())),indent=2,sort_keys=True))
