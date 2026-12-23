"""Project a complete, locally replayed poetry block without identifiers or texts."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

from measure import ARMS, SLOTS, unique


def project(result):
    roots = list(result["roots"].values())
    if (len(roots) != 4 or result["supplied"] != 96 or result["slot_digest"] != SLOTS
            or any(r["form"] != "poem" or set(r["arms"]) != set(ARMS) for r in roots)):
        raise ValueError("Expected four poetry roots and the complete scheduled block")
    output = {}
    for arm in ARMS:
        rows = [r["arms"][arm] for r in roots]
        totals = {k: sum(row[k] for row in rows) for k in
                  ("scored", "floor", "ceiling", "absolute_drift_sum", "drift_pairs")}
        missing = sum((Counter(row["unscored"]) for row in rows), Counter())
        if set(missing) - {"NOT_APPLICABLE", "CANNOT_ASSESS"} or totals["scored"]+sum(missing.values()) != 24:
            raise ValueError("Unexpected missingness")
        ranks = Counter(x for row in rows for x in row["ranks"])
        if sum(ranks.values()) != 12:
            raise ValueError("Expected three version pairs per root")
        revisions = Counter()
        for row in rows:
            a,b = row["winners"]["generic/cwr"]
            revisions[a if a == b else "changed_or_unavailable"] += 1
        output[arm] = dict(**totals, unscored=missing, ranks=ranks, revision_pair=revisions)
        if arm == "static":
            continue
        contrasts = [r["versus_static"][arm] for r in roots]
        # Each resampled root contributes its complete set of dependent version pairs.
        def delta(sample):
            n = sum(r["shared"] for r in sample)
            return sum(r["shared_stable_delta"] for r in sample)/n if n else None
        draws = sorted(d for sample in product(contrasts, repeat=4) if (d:=delta(sample)) is not None)
        output[arm]["versus_static"] = dict(
            shared=sum(r["shared"] for r in contrasts), stable_rate_difference=delta(contrasts),
            undefined=256-len(draws),
            range95=[draws[int(p*(len(draws)-1))] for p in (.025,.975)] if draws else None,
            transitions=sum((Counter(r["transitions"]) for r in contrasts), Counter()),
            complete_count_difference_bounds=[sum(r["all_three_stable_delta_bounds"][i]
                                                  for r in contrasts) for i in (0,1)])
    by_root = [{arm: dict(ranks=Counter(row["ranks"]), drift_pairs=row["drift_pairs"],
                          absolute_drift_sum=row["absolute_drift_sum"], scored=row["scored"],
                          floor=row["floor"], ceiling=row["ceiling"])
                for arm,row in root["arms"].items()} for root in roots]
    return dict(methods=output, by_root=by_root, **{k:result[k] for k in
                ("terminal_sha256","slot_digest","observations_sha256","settings","supplied")})


if __name__ == "__main__":
    replay = json.loads(Path(sys.argv[1]).read_bytes(), object_pairs_hook=unique)
    print(json.dumps(project(replay), sort_keys=True, indent=2, allow_nan=False))
