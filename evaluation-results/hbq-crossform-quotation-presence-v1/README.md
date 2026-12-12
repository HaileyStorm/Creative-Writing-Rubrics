# Literal quotation presence in the cross-form contrast

This follow-up checks the saved evidence for the [seven previously selected criterion contrasts](../hbq-crossform-extreme-states-v1/README.md) against their corresponding local artifact and context files and saved prompts. It is a literal-string check, not an assessment of whether evidence supports a judgment.

| Saved decisions | Poetry | Fiction |
| --- | ---: | ---: |
| Decisions examined | 77 | 357 |
| Decisions with at least one exact-quotation field | 47 | 354 |
| Nonempty exact-quotation fields | 59 | 651 |
| Decisions with any quotation absent from both saved artifact and context | 0 | 0 |
| Decisions without quotation fields, all with summary fields | 30 | 3 |

All 710 quotation fields occur literally in the corresponding saved artifact or context, including after the whitespace trimming used in the saved prompt. One fiction decision's quotations occur only in its context, not its artifact. One fiction decision has a saved audit entry recording conversion of a nonverbatim quotation to a summary; that decision also retains a separate quotation. No decision lacking a quotation has such an audit entry. Audit metadata describes the saved checkpoint and does not independently authenticate a provider response.

The script verifies source-input hashes and the selected saved prompt and checkpoint bindings, and checks that the source blocks appear in the saved prompts. Fiction run manifests are observed inputs rather than independently pinned by the checkpoint index. These checks do not establish what a provider actually received, resolve an evidence reference, evaluate summary truth, or show that a matching quotation is relevant or sufficient. The cohorts, texts and contexts differ, and the seven criteria were selected after their extreme outcomes were known; no causal, population, human-alignment or promotion claim follows.

`result.json` gives counts per criterion. To reproduce from the separately retained private files, run `python analyze.py --help` and provide the original finding, fiction checkpoint index, poetry completion gate and the two saved-run roots. The script reads complete local artifacts, contexts, saved prompts and evidence fields, but emits only aggregate counts. Public files do not contain those private inputs or their text.
