# Explanation and evidence fields in the cross-form contrast

This follow-up examines the saved explanation and evidence fields for the [seven criterion IDs with opposite constant states](../hbq-crossform-extreme-states-v1/README.md) in two selected development cohorts. It helps assess a narrow processing hypothesis: whether the pattern is simply the same repeated placeholder explanation.

| Saved records | Poetry | Fiction |
| --- | ---: | ---: |
| Selected decisions | 77 (7 criteria × 11 poems) | 357 (7 × 51 stories) |
| Blank notes or exact named placeholder notes | 0 | 0 |
| Nonempty reference field | 77 | 357 |
| No nonempty exact-quotation field | 30 | 3 |
| Neither a nonempty quotation nor a nonempty summary field | 0 | 0 |

Within each criterion and each cohort, every note was different by exact string comparison. That rules out one identical note repeated within those groups; it does not rule out paraphrased templates, shared assumptions or a systematic interpretation. The named placeholder check covers only three specific strings after case, whitespace and trailing-period normalization; it is not a general quality detector.

Evidence-field presence is a structural observation. It does not establish that a quotation is exact, that a reference resolves, or that the evidence is relevant or sufficient. Missing quotation fields may accompany summaries. The different field counts do not establish why the cohorts differ or that either set of verdicts was right or wrong. Fiction records are saved normalized checkpoint verdicts; poetry records are saved verdict files. The notes and evidence fields were decoded locally and can contain excerpts, but no note, quotation, story or individual judgment is included here.

The seven criteria were selected after observing extreme saved outcomes. The small, exposed cohorts differ in source, form, task and context; shared items and repeated conditions prevent independent-vote or population claims. These observations do not establish a causal mechanism, model reliability, human alignment or grounds to change the canonical rubric.

`result.json` contains per-criterion counts. To recompute it from the separately retained private inputs, run `python analyze.py --help` and provide the original finding, poetry aggregate, fiction index and two saved-run roots. The script checks their recorded hashes and emits only aggregates; the public files alone do not contain the underlying records or authenticate their historical provider.
