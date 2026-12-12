# Public evaluation artifact census, snapshot 2

This is a Git-tree inventory of tracked files under `evaluation-results/` at CWR commit `36ef76f7d5b2e5af9559009208bf2e618baedd30`. The manifest contains **2,677 paths** in **533 result directories**, referring to **2,631 distinct Git blobs**. These are files and directories, not independent studies, judgments, provider contacts, or scored leaves.

Compared by path and Git blob with the [earlier pinned census](../hbq-public-artifact-census-v1/), this snapshot has **345 added paths**, **no removed paths**, **five changed blobs at existing paths**, **2,327 unchanged paths**, and **78 newly represented result directories**. Renames would count as a removal plus an addition. The two snapshot dates differ; this describes repository changes, not when research was performed or whether underlying results are valid.

From a CWR checkout containing both commits, run:

```text
python evaluation-results/hbq-public-artifact-census-v2/census.py --repo . --verify
python evaluation-results/hbq-public-artifact-census-v2/compare.py evaluation-results/hbq-public-artifact-census-v1/manifest.jsonl
```

The first command reads the exact pinned earlier census implementation from the new snapshot's Git object, verifies its SHA-256, and reuses its tree parser with the new pinned commit. It verifies `manifest.jsonl` and `summary.json`; the second reproduces `delta.json`. The snapshot predates this census package itself. These are public tracked paths only. The inventory excludes untracked and private artifacts, later files and external sources, and does not reconstruct individual requests, attempts, verdicts, leaf results, provider identity, source custody or completion. The wider research census remains incomplete.
