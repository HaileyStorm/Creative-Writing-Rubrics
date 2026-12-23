"""Recount the frozen screen and grade collapses from public aggregate counts."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(condition):
    if not condition:
        raise ValueError("Inconsistent imagery aggregate")


def credit(row, n):
    check(row["agree"] + row["ties"] + row["reverse"] == n)
    if n == 0:
        check(row["estimate"] is None)
        return None
    value = Fraction(2*row["agree"] + row["ties"], 2*n)
    check(abs(float(value) - row["estimate"]) < 1e-12)
    return value


def main():
    raw = (HERE/"primary.json").read_bytes().replace(b"\r\n", b"\n")
    primary = json.loads(raw)
    secondary = json.loads((HERE/"resolution.json").read_bytes())
    check(secondary["primary_sha256"] == sha256(raw).hexdigest())
    check(primary["allocated"] == primary["receipts"] == 123)
    size = primary["common"]
    check(sum(secondary["levels"]) == size == secondary["common"])
    panel = primary["pairs"]["all"]
    n = panel["strict"]
    check(n + panel["reader_ties"] == size*(size-1)//2)
    methods = panel["methods"]
    rates = {key:credit(row,n) for key,row in methods.items()}
    screen = "inconclusive"
    if size >= 20 and n >= 100:
        passes = (rates["graded"] >= rates["cwr"] + Fraction(1,20)
                  and rates["graded"] >= max(rates["direct"], rates["words"])
                  and methods["graded"]["ties"] < methods["cwr"]["ties"])
        screen = "pass" if passes else "fail"
    check(screen == primary["screen"])
    print(size, "poems;", n, "strict pairs; screen:", screen)
    for key,rate in rates.items():
        print(key, float(rate) if rate is not None else "undefined")
    for name,group in secondary["estimates"].items():
        matrix = group["higher_reader_grade_by_lower_reader_grade"]
        check(len(matrix)==5 and all(len(row)==5 for row in matrix))
        if name in primary["pairs"]:
            check(all(group["methods"][k] == v for k,v in primary["pairs"][name]["methods"].items()))
        for k in group["methods"].values():
            credit(k, group["strict"])
        for cut, key in enumerate(("graded","present","vivid","active","transformative")):
            levels = [int(i >= cut) if cut else i for i in range(5)]
            parts = [0,0,0]
            for high,row in enumerate(matrix):
                for low,count in enumerate(row):
                    x,y = levels[high], levels[low]
                    parts[1+(x>y)-(x<y)] += count
            check(parts == [group["methods"][key][k] for k in ("reverse","ties","agree")])
        print(name, group["strict"], "strict pairs: grade and four cuts verified")


if __name__ == "__main__":
    main()
