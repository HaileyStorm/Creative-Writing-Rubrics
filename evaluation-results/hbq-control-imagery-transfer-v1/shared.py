"""Check shared-reader ordering on the opened poetry data, not the controls."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hbq-graded-imagery-41-20261223"))
from combine import REPEAT
from repeat_metrics import DRAWS, SEED, SCALES, interval, matched_inputs


def analyze(root):
    first, second, votes, _ = matched_inputs(root / "predictions-v1.private.json",
        root / "repeat-v1.private.json", root / "reader-means-v1.private.json", REPEAT)
    rng = np.random.default_rng(SEED)

    def draws(n):
        return np.vstack([np.ones(n, dtype=int), rng.multinomial(n, np.full(n, 1/n), DRAWS)])

    readers, poems = draws(votes.shape[1]), draws(len(votes))
    i, j = np.triu_indices(len(votes), 1)
    valid = (votes[i] > 0) & (votes[j] > 0)
    common = readers @ ((votes[i] - votes[j]) * valid).T
    sums, counts = readers @ votes.T, readers @ (votes > 0).T
    separate = sums[:, i]*counts[:, j] - sums[:, j]*counts[:, i]
    available = valid.any(axis=1)
    same_length = np.array([first[a]["words"] == first[b]["words"] for a, b in zip(i, j)])
    weight = poems[:, i]*poems[:, j]

    def order(panel, key):
        x = [row[key] for row in panel]
        return np.array([(x[a] > x[b]) - (x[a] < x[b]) for a, b in zip(i, j)])

    for label, mask in (("all", available), ("equal", available & same_length)):
        a, b = separate[0, mask], common[0, mask]
        print(label, "pairs, reversed, lost to tie, gained from tie, shared ties",
              len(a), sum(a*b < 0), sum((a != 0) & (b == 0)),
              sum((a == 0) & (b != 0)), sum(b == 0))
        scores = {}
        for name, target in (("separate", separate), ("common", common)):
            signed = np.sign(target[:, mask])*weight[:, mask]
            denom = abs(signed).sum(axis=1)
            if not denom.all():
                raise ValueError("no strict pairs")
            for key in (*SCALES, "words"):
                x, y = [order(p, key)[mask] for p in (first, second)]
                measures = [.5 + .5*(signed @ z)/denom for z in (x, y)]
                if key != "words":
                    measures.append((signed @ np.where(x == y, x, 0))/denom)
                scores[name, key] = np.array(measures)
                print(name, key, np.round(scores[name, key][:, 0], 5))
        for key in ("cwr", "direct", "words"):
            for axis, metric in enumerate(("first", "repeat", "net")[:len(scores["common", key])]):
                print("common graded minus", key, metric, interval(
                    scores["common", "graded"][axis] - scores["common", key][axis]))


if __name__ == "__main__":
    analyze(Path(sys.argv[1]))
