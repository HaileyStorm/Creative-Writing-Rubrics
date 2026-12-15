# Multilingual creativity data: ID and story alignment

A prospective CWR comparison uses the English participant stories and human ratings in the authors’ original-language workbook. A separately distributed English DSI file has the same set of 152 IDs, but **the ID is not a safe cross-file story key in these saved versions**: only one ID is associated with exactly the same story text in both files. This finding concerns the saved files, not which source is correct or whether the authors’ reported results are affected.

| Check | Count |
| --- | ---: |
| IDs present in both files | 152/152 |
| Same ID and exact story text | 1/152 |
| Exact story text found under a different ID | 146/152 |
| Exact text found anywhere in the workbook | 147/152 |
| Whitespace-normalized text found anywhere in the workbook | 151/152 |
| Exact text matches whose `orig_index` equals the zero-based workbook data row | 147/147 |
| Normalized text matches whose `orig_index` equals the zero-based workbook data row | 151/151 |

For CWR’s privately frozen 48-story selection, 47 stories have an exact text match in the DSI file and all 47 have a different file ID but a matching original index. One has no exact text match. These counts do not reveal individual stories or ratings. A private projection of the adjacent DSI values is retained as a **candidate only**: the source files and index do not establish that those values were computed from the adjacent story text. No DSI value is used as a verified matched comparator yet.

The [authors’ paper](https://cris.unibo.it/retrieve/c9a74efc-d750-424c-8769-9cf7ddcbb6d4/Luchini%20et%20al_2025_MultilingFTmanuscript.pdf) describes trained raters’ 1–5 comparative creativity judgments, and five-fold validation of its multilingual models. Its published preparation code matches the translated and original files by trimmed ID. We have not established the intended ID namespaces, how the DSI column was produced, or whether the observed mismatch affects that code or any reported result. Do not infer corruption or a wrong result from these checks alone. The authors’ available fold runner prints fold-level correlations; no per-story out-of-fold prediction file was identified in the inspected OSF listings. A separately listed model file is not demonstrated to be the correct held-out model for any selected story.

[audit.json](audit.json) records the aggregate counts and pinned input hashes. [audit_mapping.py](audit_mapping.py) reproduces the mapping from the original public files and optionally the project’s private selection:

```text
python -B audit_mapping.py --csv <English_DSI.csv> --workbook <English_Story_Rating_fixed.xlsx> --output <new-audit.json>
```

Add `--selection <selection-v1.json>` to reproduce the selected-subset counts. The files are available through the authors’ [OSF project](https://osf.io/x79fm/). The audit reads the original file bytes, decodes only the workbook’s ID/story cells and the CSV’s ID/story/original-index fields, and redacts the CSV rating and DSI fields before text decoding. No individual story, participant ID, human rating or model prediction is published here. Exact and normalized text matching, row indexing and equal byte hashes establish the stated mapping, not human-reference independence, model-training independence or a paired comparison result. Frozen historical results and source data remain unchanged.

## Saved DSI and text length: a provenance clue

For the 147 CSV rows with an exact workbook-text match and a finite saved DSI value, the association between saved DSI and word count is Spearman 0.630 when length is taken from the text on the same CSV row, versus 0.032 when length is taken from the workbook story reached by the CSV ID. For character count, the corresponding values are 0.705 and 0.015. The same rows are used in both columns. Word count means whitespace-separated tokens; these are not the authors’ tokenizer counts. Pearson correlations and exclusion counts appear in [dsi-length.json](dsi-length.json).

This is a post-hoc, label-free diagnostic. The stronger same-text association is consistent with the DSI value belonging to that text, but length correlation is indirect and cannot verify individual scores or establish how they were generated. It does not measure human alignment, establish a causal effect of length, or prove an error in the authors’ work. A separate standard-library correlation and rank recount matched all four Pearson and four Spearman values.

The [original DSI tutorial](https://osf.io/ath2s/) specifies BERT-large, sentence tokenization and layers 6 and 7; we inspected its code but did not run the model. The aggregate is reproducible from the same pinned sources with `python -B dsi_length.py --csv <English_DSI.csv> --workbook <English_Story_Rating_fixed.xlsx> --output <new-result.json>`. This script decodes the CSV’s DSI column and input-text fields, but not human ratings, and publishes no individual scores or stories.
