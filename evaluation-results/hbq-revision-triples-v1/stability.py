"""Assess each edit against its draft under two orders and two readings."""
from collections import Counter, defaultdict
import json
from pathlib import Path

from analyze import ARMS, decode
from hbqrs.pairwise_order_v1 import reconcile_revision_orders


def analyze(data):
    totals = defaultdict(Counter)
    for (_, form), group in decode(data).items():
        def reading(first, t):
            choice, edits = group[first, t]
            other, = set(ARMS)-{first}
            displayed = {first:"A", other:"B", "tie":"TIE", "unclear":"CANNOT_ASSESS"}
            return dict(choice=displayed[choice], A=edits[first], B=edits[other])

        result = reconcile_revision_orders(
            reading("cwr",0), reading("generic",0), forward_repeat=reading("cwr",1),
            reverse_repeat=reading("generic",1), explain_changes=True)
        for arm, identity in zip(ARMS, ("ORIGINAL_A", "ORIGINAL_B")):
            for field, report in result["assessment_changes"][identity].items():
                for axis, values in report.items():
                    totals[form,arm,field,axis].update(values)
    return [{"form":f,"arm":a,"field":k,"axis":p,"counts":counts}
            for (f,a,k,p),counts in sorted(totals.items())]


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("result.json").read_bytes())
    print(json.dumps(analyze(data), indent=2, sort_keys=True))
