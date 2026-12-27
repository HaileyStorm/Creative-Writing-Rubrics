# CWR independent model-review metadata (2026-12-27)

This is a **metadata-only** transfer from four companion grader research studies: Atlas, Bindery, Contrastlab and Thread. These are independent Sol and Astra editorial opinions, not human judgments, official full CWR scores, or Qwen4 self-grades. The data are useful for auditing/joining partial CWR criterion responses and comparative labels in a private research corpus with matching input hashes. They are not a stand-alone text training dataset: no original stories, briefs, full prompts, quotes, generated reasons, credentials, or private owner material are published.

| Study | Development reviewer records | Calibration reviewer records | Withheld review records |
|---|---:|---:|---:|
| Atlas | 42 | 12 | 36 |
| Bindery | 112 | 0 | 44 |
| Contrastlab | 48 | 0 | 70 |
| Thread | 96 | 12 | 80 |
| Total | 298 | 24 | 230 |

The development file covers 125 distinct study-root keys and 16,760 selected criterion response cells (including masks), plus 308 separately elicited absolute editorial score observations. The calibration file covers 9 distinct study-root keys, 960 selected criterion response cells and 24 editorial scores. Thread has two histories per family, comparative preferences and independent engagement/economy ordinal scores; its eight CWR questions were **guidance only**, never individual criterion labels. The rows have two reviewers per pair/history, so these counts are not independent stories. The previous held/test partitions and external professional comparisons remain unexported; calibration rows are separate and explicitly ineligible for fitting. Preserve family-level and writer-run partitions. Any identical input hash later encountered in held data must be quarantined from training.

## File format

* `development-review-metadata.jsonl`: original train-role reviews only.
* `calibration-review-metadata.jsonl`: prior calibration records, `train_eligible:false`.
* `criteria.json`: exact selected CWR leaf IDs in instrument-specific group/answer order; original effective weights for Contrastlab. Atlas/Bindery requested positive unweighted answer bits; not canonical CWR aggregate scores.
* `source-receipt.json`: SHA-256 of original project artifacts, exact CWR app commits and counts. Paths within this receipt are logical identifiers relative to the source study workspace, not public downloads.

Each record keeps its original study/root, role, model name and thinking level (as recorded in the study), original presentation order, canonical candidate A/B SHA-256 computed over exact UTF-8 text, and available canonical-order labels. Text-construction recipe separates brief/context hashes from the candidate when the original instrument did. A and B in the record denote canonical candidate order, not the possibly reversed presentation. Editorial scores are direct 0–100 independent estimates, and choices are separate A/B/TIE outcomes. An unresolved choice is JSON null. Do not infer a choice from the scores.

Atlas/Bindery labels use `1` = YES, `0` = NO and `x` = combined inapplicable/insufficient evidence mask. The original instrument did not distinguish these two states, so do not convert `x` into either a NO or a more specific missing-verdict code. Contrastlab retains raw `Y` = YES, `N` = NO, `A` = NOT_APPLICABLE, `U` = CANNOT_ASSESS. In both cases the answer strings directly follow the per-group criterion order; masked leaves do not enter module scores. Thread engagement/economy values are ordinal 0–4.

## Source and publication limitations

* Atlas (synthetic complete English story revisions): five independent writing runs of Sol 6.2 Medium, Astra 6.3 Medium and Astra 6.3 Low. Separate blind Sol/Astra Medium reviews in opposite order.
* Bindery (English works and local research edits): literary works recovered from edition-pinned [Standard Ebooks](https://standardebooks.org/) sources carrying US public-domain and CC0 contribution statements; jurisdiction-specific rights can vary. Each row preserves its edition manifest URL, revision and original file path. Edits are donor-derived research alternatives, not new edition releases. No source or edit text is included. Blind reviewers Sol 6.2 Medium and Astra 6.3 Medium.
* Contrastlab (synthetic development scene, revision, poetry and flash pairs): independent Astra Medium development writer; blind Astra Medium and Sol Medium reviews. Fifteen co-rated professional benchmark pairs remain unexported along with the original held synthetic cases, to preserve public/private and provenance boundaries.
* Thread (synthetic English story histories and contextual endings): independent Sol Medium, Astra Medium, Astra Low writing runs, with separate Sol/Astra Medium reviewers. Two framed external public-domain controls, and all held synthetic families, are unexported.

The rubric pins are [CWR 1.4.18](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/57a04d2fc6e2512cdea4dbf32c8597e376a8ac4d) and [CWR 1.4.22](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/a8d89372a45be8774b59feae5eddf72c28e05743). The selected observations do not form the complete leaf bundle, and must never be substituted for canonical CWR overall grades. The CWR project license and any underlying source rights continue to apply; this metadata transfer makes no new grant of rights to underlying texts.

Reviewers and presentation order are partially confounded, model families recur among both reviewers and writers, and strong performance on these labels need not transfer to actual human literary preference. Disagreement and equivalence are preserved as individual reviews. No new model calls, grading or training were made to produce the metadata.
