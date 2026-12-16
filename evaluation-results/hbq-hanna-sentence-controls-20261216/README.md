# HANNA coherence: saved sentence-similarity controls

This post-hoc development comparison matches previously published sentence-similarity features to all 48 stories in the existing balanced HANNA panel, with two stories for each of 24 prompts. It asks whether the higher score agrees with the previously opened mean of three readers on **coherence**. It does not evaluate overall writing quality or the canonical CWR rubric.

Six of the 24 pairs have tied reader means and are excluded. Among the remaining 18, a model tie receives half credit:

| Method | Agree | Model tie | Oppose | Pair credit |
| --- | ---: | ---: | ---: | ---: |
| Direct baseline | 2 | 11 | 5 | 0.417 |
| Direct child20 | 7 | 1 | 10 | 0.417 |
| Adjacent-sentence similarity | 7 | 0 | 11 | 0.389 |
| Similarity one sentence apart | 9 | 0 | 9 | 0.500 |
| Word count | 11 | 0 | 7 | 0.611 |

These are small, dependent comparisons, not a ranking of methods. A 3,000-draw prompt-group bootstrap conditional on this panel gives a 95% interval of −0.333 to 0.300 for adjacent similarity minus child20, and −0.179 to 0.353 for one-sentence-apart similarity minus child20. The bootstrap resamples the 24 prompt pairs and excludes tied references within each draw; it does not correct for selecting this analysis after seeing the data. The earlier balanced-panel report used a different denominator for its 24-pair summary, giving half credit for reader ties; these numbers exclude those six pairs.

For the same 48 stories, both direct judges reported coherence coverage for 48/48. On their 0–5 score scale, the baseline has 42/48 scores at or below 1 and 0/48 at or above 4; child20 has 7/48 and 3/48 respectively. Neither has an exact 0 or 5. The similarity and word-count controls do not share this bounded score scale. The direct baseline and child20 are six-dimension judges, not canonical CWR outputs.

All 48 external feature rows matched uniquely, with no missing first- or second-order similarity. The external preprocessing truncated 31/48 stories at a final punctuation mark: 19 by more than 10 characters and eight by more than 50, up to 341 characters. Formatting was also changed. The original direct judges received the original text; the exact text views are consequently not equivalent. The source's saved TextDescriptives features were reused rather than recomputed, and its documentation identifies `en_core_web_sm`. Their provenance does not establish the text view actually seen by the readers.

The inputs and three-reader references were already used for development; shared readers and prompts do not constitute independent observations. No new grading, fitting, confirmation, rubric promotion or provider call occurred. The 954 strict all-story pairs in the aggregate mix prompts and are secondary, confounded by prompt and story differences.

## Provenance and reproduction

The external features and text matching come from [Final_Project_LING_430](https://github.com/emilia-cichocki/Final_Project_LING_430) at revision `180ab68f2692f1d3f972f14fd50e1a74e68185f3`, with Git blobs `b8f493ec93c8c8d3f4a7fd6893c78f5e7b711896` (transcripts) and `0d2ce0a74f26eaa57599e3d872655b0662141a01` (features). See the earlier [CoheSentia control](../hbq-cohesentia-textdescriptives-20261216/README.md) and [balanced HANNA development report](../hbq-hanna-balanced24-development-v1/README.md) for their separate source and model limitations.

`analyze.py` verifies the retained plan, source pins and original admitted terminal records, selectively reads the already-opened reference means, and emits aggregate counts only. It can use locally retained text-only/feature-only projections or both exact source CSVs with `--source-transcripts` and `--source-features`; the CSV parser necessarily reads the full source files in memory, including other columns. The protected local inputs are not redistributed. The two source formats were checked against the same earlier aggregate; the additional direct-score distribution was then generated from the same admitted records. See [aggregate.json](aggregate.json) for counts, source hashes and intervals.
