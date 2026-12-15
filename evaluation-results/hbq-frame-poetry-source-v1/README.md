# Prospective source: sonnet imagery judgments

Frame and colleagues studied imagery and aesthetic judgments of 16 contemporary sonnets in three presentation modes. Their [manuscript](https://experientiallearning.mst.edu/media/administrative/experientiallearning/documents/experientiallearning/ugrc-oncampus/2024oralandposters/oralsession2024/FrameJ.OralPaper.2024.pdf) reports 81 participants in the text-only condition after exclusions, and asks about the vividness of imagery evoked by each poem. This could support a construct-specific comparison with the existing poetry imagery diagnostic and direct vividness judgment; it is not a broad measure of literary quality or imagination.

The authors' [public OSF project](https://osf.io/3h5er/) supplies a workbook with distinct `data` and `demogs` sheets. Its data sheet has participant, condition, poem-number and four rating columns. A metadata-only scan of the downloaded workbook found:

| Property | Workbook |
| --- | ---: |
| Participant keys | 246 |
| Text / audio / combined participant-condition groups | 87 / 78 / 81 |
| Poem-number keys | 16 |
| Participant-condition groups with all 16 poem keys | 246 |
| Duplicate participant-condition-poem rows | 0 |
| Demographics keys matching a data key exactly | 246 of 246 |

The workbook counts agree with the manuscript's *initial* 246 participants, whereas its reported analysis uses 233: text/audio/combined 81/74/78. It says eight people correctly identified a poem and five were not native English speakers. A later field-encoding scan found 233 exact 'English' language responses, 11 other values and two blanks; recognition has 133 exact 'no' responses, 98 other responses and 15 blanks. Other free-text values were suppressed. The coincidence of 233 exact language strings with the published sample size does not identify native speakers or reproduce the authors' exclusions; correctly identifying a poem requires interpreting the response against the stimuli. [Aggregate](exclusion-field-metadata-v1.json) and [extractor](inspect_exclusion_metadata.py) expose no individual responses. An analysis using the raw 87 text-condition participants should not be represented as the paper's 81-person sample without an explicit, verified exclusion decision.

The manuscript appendix lists poem numbers, titles and authors, but a number-to-exact-text link to what participants saw has not been independently verified. The public OSF listing exposed only the workbook; it did not provide a separate stimulus-text file in the inspected listing. Many poems are contemporary. Rights to reuse or submit the texts to a hosted model, source version, formatting, prior exposure and potential overlap remain unestablished. The paper reports low individual-rater agreement for aesthetic appeal; individual imagery ratings are also subjective and should not be treated as an expert gold standard. Only the text-only condition would match a text-only model comparison directly.

No numerical rating values, participant identifiers or poem texts were emitted by these metadata projections. The later scan interpreted the language and recognition fields only as the broad categories stated above, not as verified participant eligibility. The public manuscript's numbered title/author list and aggregate findings have been seen; the underlying poem-level outcomes have not been examined in this work. This is an identified source, not a frozen or verified unused confirmation cohort. Any later study needs a genuinely motivated candidate, declared comparator and analysis, appropriate source use and exact input/reference linkage before its outcomes are opened.

## Reproduction

`inspect_metadata.py` reads the exact private OSF workbook SHA-256 `e9197d58e9f806cccc994f7db12b5de087f02e38bb1bb941c49f2ae0231df348`, projects only subject/condition/poem keys, and writes the accompanying aggregate. It does not publish the workbook, identifiers or individual responses. The exact raw key comparison does not authenticate identity or establish inclusion in the published analysis. The first local metadata output was superseded by the v2 output, which additionally checks participant/poem coverage and duplicate rows.
