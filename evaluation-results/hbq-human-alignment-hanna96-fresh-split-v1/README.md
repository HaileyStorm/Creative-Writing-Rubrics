# HANNA96 Fresh Residual Split v1

> **Current reserve status (2026-12-15):** The earlier 24-group development
> analysis opened selected reference means from 24 of the 25 reserve groups.
> A later local comparison of [third-party HANNA predictions](https://github.com/cromonHarry/hanna-story-evaluator/tree/a0f64d8eddc971e8207d82f0658dce29f06a8913)
> decoded rows containing human-score fields in memory. Exact story-and-prompt
> matching found 16 reserved stories across 15 groups in those files, including
> one story in the one group not used by the 24-group analysis. The matching
> script did not print or save individual scores; a web preview displayed
> several example rows. The third-party score values were not independently
> reconciled to the original annotations. Treat the
> remaining group as reference-exposed, not an unopened confirmation group.
> The historical split and its frozen bytes remain unchanged.

> **Later status (2026-12-10):** The unopened designation below describes the original split publication, not current availability. The future-confirmation groups were subsequently evaluated in the [Sol result](../hbq-human-alignment-optimizer-v10-fresh96-confirmation-sol-result-v1/README.md). Selected reference means from 24 of the 25 reserve groups were later used in an [amended development analysis](../hbq-hanna-balanced24-development-v1/README.md); the remaining group is not certified unused. The frozen manifest and private partition remain unchanged.

This package exposes only a score-blind 32-item validation split from the 57 HANNA prompt groups not present in Fresh88. Sixteen validation groups are open. The remaining 16 future-confirmation and 25 reserve groups are locally held as `privately_frozen_unopened`: their source groups, stories, prompts, targets, and partition seed do not appear in this public projection.

The source is the MIT-licensed `hanna_stories_annotations.csv` at upstream commit `282f27536a5d05ad4ce14298abcd70c45668fed2`, pinned to 13,219,167 bytes and SHA-256 `ef59054d27fa32def06cfdc57243b1dd09c7e71f40b6d9d43fecfbf60e59026b`. Its Git blob object ID is SHA-1 `2eec3bbf5b1363a998dbf73199228e4fe13405ca`; it is not labeled as SHA-256.

Validation groups are ranked with `sha256('hanna96-fresh-split-v1|202608311|' + prompt_group_id)`. Within each open group, non-Human story IDs are independently ranked with that seed, group ID, and story ID; the first two are selected before any six-dimension annotation aggregation. Each selected target is the mean of exactly three finite annotations. The private freeze uses a separately generated local cryptographic seed and is committed publicly only by SHA-256.

Rebuild into a new target only:

```powershell
python study.py --freeze-private --source $HANNA_CSV --private-root $PRIVATE_ROOT
python study.py --build-public --source $HANNA_CSV --private-root $PRIVATE_ROOT --output .\new-manifest.json
```

Verify the tracked materialization against the exact source:

```powershell
python study.py --verify --source $HANNA_CSV --private-root $PRIVATE_ROOT
```

The tracked `manifest.json` is canonical JSON with SHA-256 `ca5adea2288d9c01ddf3aeb0c6239ac2c550d26095a2c66a928d90511f4afb16`; its private-freeze commitment is `442c564da1933b5e5b444046748db88dfce6725b23a87bba099e524167102410`. This is source/split provenance only: it makes no provider calls and contains no DSPy, Optuna, runtime, or alignment-result claim.
