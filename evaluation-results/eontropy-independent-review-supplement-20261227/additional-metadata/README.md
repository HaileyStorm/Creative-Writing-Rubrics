# Additional independent CWR-linked teacher metadata (2026-12-27)

This append-only supplement preserves 132 development and 28 calibration blinded ranking records and 44 complete native CWR grade records from additional studies. It contains no story text, original briefs/prompts, reviewer quotes, rationales, private owner content, credentials or raw provider responses. It does not publish held qualification labels. All records are machine judgments, not human annotations.

## Complete official CWR grades — Corate

* `development-full-cwr-metadata.jsonl`: eight Astra Medium 1.4.16 native SCORED poetry records from previously eligible open training requests (WritingPreferenceBench and HelpSteer3).
* `crossfold-full-cwr-metadata.jsonl`: 36 Sol Medium 1.4.16 native SCORED prose passage records from all three variations of each of 12 previously exposed LAMP professional editing families. These retain the original group-level cross-validation assignment; `train_eligible:false` because there is no single universally permitted training partition. Do not train on a fold reserved for evaluation in the original protocol.
* `full-cwr-criteria.json`: exact ordered leaf IDs and grouping for each native bundle, aligned to the compact `Y` YES / `N` NO / `X` NOT_APPLICABLE / `U` CANNOT_ASSESS strings. Official overall grade, applicable coverage and weighted module pass percentages are independent grade fields; never replace one by combinations of others.

All 44 records were admitted by strict_import_v7, and the original report SHA-256 matched the immutable study summary; all verdict IDs were checked against the compiled leaf sequence. Confidence zero in the source is only a schema-required placeholder. Twelve additional Astra High repeat judgments are held back as they were reserved for repeat consistency checks. Underlying source data stay outside this export; source release URLs, artifact/request hashes and family IDs are included. Rights to those sources remain with their respective owners. LAMP professional human ballots are not included in these AI annotation rows or conflated with them.

## Editorial rankings — Whole, Sibling, Curriculum

* `development-rank-metadata.jsonl`: original train-role rank arrays (32 Whole, 48 Sibling, 52 Curriculum).
* `calibration-rank-metadata.jsonl`: original calibration-only rank arrays (16 Sibling, 12 Curriculum).

Each row retains canonical candidate hashes, brief hash, family, original presentation permutation and the separate dense ranks for five fields (overall, voice, movement, freshness, effect). A rank of 1 is best, tied ranks are intentional. Whole and Sibling also preserve original task validity and ordinal margin codes: V valid, F fails request, U unresolved; gap 0 means equivalent strongest alternatives and larger codes are original ordinal reviewer judgments. All three studies report independent Sol/Astra Medium reviewer families and opposite presentation ordering, but the exact lane-to-model mapping was not established from the public-safe methods ledger; the exact lane and documented available model pool are preserved without guessing identity. Rubrics supplied guidance rather than full individual criteria. These are not full CWR score records.

Original CWR commits: Whole [1.4.20](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/0b3b9b18510044f91ff2e60435f1f1e7b6bb8c9e), Sibling [pinned revision](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/fa73e57ecfad42d8015c812f817faba3b620b401), Curriculum [1.4.21](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/6369e516613dd93fc847d12e02fc4b6670c3dd36), Corate [1.4.16](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/82b56f09e5451aa1814ae043f65933ccad6a5ebf). Preserve all fixed splits and source/license boundaries. The numeric results and question identifiers are provided for auditing and exact candidate joins, not as evidence of redistribution rights for any underlying texts.

`source-receipt.json` binds original source artifact hashes to exported review counts. Withheld minimum counts enumerate the primary held ranking cohorts and reserved Corate repeat ratings only; additional held individual-grade and later controls were excluded and are not counted. No new judging, fitting, or provider contact took place.
