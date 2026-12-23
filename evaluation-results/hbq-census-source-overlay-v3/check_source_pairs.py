"""Recheck historical public Git objects without importing study code."""
import argparse
import json
from pathlib import Path

from overlay_base_offline import require, sha
from overlay_v3 import git_read

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path, help="local CWR history")
    args = parser.parse_args()
    rows = json.loads((HERE / "source-pairs.json").read_bytes())
    require(len(rows) == len({(r["study"], r["key"]) for r in rows}) == 8,
            "Expected eight distinct declaration keys")
    missing = 0
    for row in rows:
        study, key = row["study"], row["key"]
        contract = (HERE.parent / study / "study-contract.json").read_bytes()
        require(sha(contract) == row["contract_sha256"], f"Changed declaration: {study}")
        pins = json.loads(contract)["pins"]
        declared = pins[key]
        require(len(declared) in (7, 40) and row["commit"].startswith(declared),
                f"Commit differs: {key}")
        expected = pins[key.removesuffix("_commit") + "_sha256"]
        require(expected == row["sha256"], f"Digest differs: {key}")
        raw = git_read(args.repository.resolve(), row["commit"], row["path"])
        if raw is None:
            missing += 1
            state = "unverified"
        else:
            require(sha(raw) == expected, f"Object differs: {key}")
            state = "byte_match"
        print(state, study, key, row["commit"], row["path"])
    print(f"{len(rows)-missing} matched; {missing} unverified")
    return int(bool(missing))


if __name__ == "__main__":
    raise SystemExit(main())
