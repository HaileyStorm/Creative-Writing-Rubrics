"""Post-hoc equal-reader alignment and repeatability on the same two passes."""
import json
import sys

import numpy as np

from repeat_metrics import DRAWS, FIRST, READERS, SCALES, SEED, interval, matched_inputs


def analyze(first, second, votes, *, single=False, equal_words=False):
    covered = np.flatnonzero(votes.any(axis=1))
    ratings = votes[covered].T.astype(np.int32)
    readers, poems = ratings.shape
    if (readers, poems) != (51, 40):
        raise ValueError("Unexpected coverage")
    i, j = np.triu_indices(poems, 1)
    if equal_words:
        same = [first[covered[a]]["words"] == first[covered[b]]["words"] for a,b in zip(i,j)]
        i, j = i[same], j[same]
    valid = (ratings[:, i] > 0) & (ratings[:, j] > 0)
    gap = (ratings[:, i] - ratings[:, j]) * valid
    truth = np.sign(gap)
    strict = truth != 0

    def order(panel, key):
        scores = [panel[k][key] for k in covered]
        return np.array([(scores[a] > scores[b]) - (scores[a] < scores[b])
                         for a, b in zip(i, j)], dtype=np.int32)

    directions = {"words": order(first, "words")}
    counts = {}
    for key in SCALES:
        a, b = order(first, key), order(second, key)
        stable = np.where(a == b, a, 0)
        directions.update({key + "_first": a, key + "_second": b, key + "_net": stable})
        masks = {"right_twice": stable * truth == 1, "wrong_twice": stable * truth == -1,
                 "flip": a * b < 0, "tie_twice": (a == 0) & (b == 0),
                 "tie_once": (a == 0) != (b == 0)}
        counts[key] = {k: int((strict & mask).sum()) for k, mask in masks.items()}
        if sum(counts[key].values()) != strict.sum():
            raise ValueError("Incomplete repeat partition")
    fixed = np.stack(list(directions.values())).T
    rng = np.random.default_rng(SEED)

    def weights(n):
        return np.vstack([np.ones(n), rng.multinomial(n, np.full(n, 1/n), DRAWS)]).astype(np.int32)

    rw, pw = weights(readers), weights(poems)
    blocks = []
    for start in range(0, DRAWS + 1, 32):
        r, p = rw[start:start+32], pw[start:start+32]
        pair = p[:, i] * p[:, j]
        # Exclude every copy of the focal identity; all methods use identical support.
        distinct = (r > 0).astype(np.int32) @ valid
        if distinct.min() < 3:
            raise ValueError("Fewer than two other distinct readers")
        peers = np.sign((r @ gap)[:, None, :] - r[:, :, None] * gap)
        denom = pair @ strict.T
        signed = pair[:, None, :] * truth
        margins = np.concatenate([signed @ fixed, (signed * peers).sum(axis=2, keepdims=True)], axis=2)
        if single:
            # Expected sign from one other reader, counting their ties as zero.
            other = (r @ truth)[:, None, :] - r[:, :, None] * truth
            seen = (r @ valid)[:, None, :] - r[:, :, None] * valid
            one = (signed * (other / seen)).sum(axis=2, keepdims=True)
            margins = np.concatenate([margins, one], axis=2)
        active = r * (denom > 0)
        if not active.sum(axis=1).all():
            raise ValueError("No eligible readers")
        fractions = margins / np.maximum(1, denom)[:, :, None]
        blocks.append((fractions * active[:, :, None]).sum(axis=1) / active.sum(axis=1)[:, None])
    names = [*directions, "peers"]
    if single:
        names.append("single")
    metrics = {key: x if key.endswith("_net") else .5 + .5*x
               for key, x in zip(names, np.vstack(blocks).T, strict=True)}
    gaps = {}
    if single:
        for key in ["words", "peers", *(k for k in directions if k.endswith(("_first", "_second")))]:
            gaps[key + "_minus_single"] = metrics[key] - metrics["single"]
    for key in ("graded", "confidence", "cwr"):
        for suffix in ("_first", "_second", "_net"):
            gaps[key + "_minus_direct" + suffix] = metrics[key + suffix] - metrics["direct" + suffix]
    for key in ("direct_first", "direct_second", "words"):
        gaps[key + "_minus_peers"] = metrics[key] - metrics["peers"]
    for suffix in ("_first", "_second"):
        gaps["direct_minus_words" + suffix] = metrics["direct" + suffix] - metrics["words"]
    for suffix in ("_first", "_second", "_net"):
        gaps["graded_minus_cwr" + suffix] = metrics["graded" + suffix] - metrics["cwr" + suffix]
    return dict(readers=readers, poems=poems, possible=int(valid.size), missing=int((~valid).sum()),
                strict=int(strict.sum()), reader_ties=int((valid & ~strict).sum()),
                peer_range=[int(valid.sum(axis=0).min()-1), int(valid.sum(axis=0).max()-1)],
                pooled=counts, estimates={k: interval(v) for k, v in metrics.items()},
                differences={k: interval(v) for k, v in gaps.items()}, draws=DRAWS, seed=SEED)


if __name__ == "__main__":
    single = sys.argv[-1] == "--peer"
    first, second, votes, _ = matched_inputs(*(sys.argv[1:-1] if single else sys.argv[1:]))
    if single:
        result = {name: analyze(first, second, votes, single=True, equal_words=equal)
                  for name, equal in (("all", False), ("equal_words", True))}
    else:
        result = analyze(first, second, votes)
    result.update(first_sha256=FIRST, repeat_sha256=sys.argv[4], readers_sha256=READERS)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
