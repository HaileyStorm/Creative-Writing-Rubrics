# Historical four-state agreement: composition and retention

This code-only package reproduces a descriptive decomposition from an already-public aggregate. It includes no observed decomposition result, private data, individual labels, creative text, human references, native responses, account information or private execution receipt. It uses Python's standard library only.

## Research question

The parent study reports repeat agreement, state frequencies and descriptive kappa. This descendant separates the difference in raw repeat agreement between its two historical cohorts into state-composition and state-conditional-retention components. It does not fit weights, thresholds, models, calibration, alternative state groupings or an improved rubric.

For each state, let C be the published four-by-four pair table and P its total. Define e_s as row sum plus column sum, p_s = e_s/(2P), and r_s = 2C_ss/e_s. Diagonal counts contribute twice to endpoints. With all ten unordered pairs of five repeats retained, each raw label contributes four endpoints. The analyzer verifies p_s against the saved raw-label proportion and verifies the published observed agreement, sample-margin expected agreement, kappa, count partitions, complete geometry and per-item/cohort sums.

For later minus original, it computes the exact identity:

    DeltaPo = sum((p_l-p_o)(r_l+r_o)/2)
            + sum((r_l-r_o)(p_l+p_o)/2).

The first sum is the composition component and the second the retention component. Signed state contributions and cancellations remain visible. A state absent from either cohort makes the whole decomposition undefined; no missing retention value is invented. Per-item summaries are context only, not additional observations.

These are symmetric repeat-pair endpoint quantities. Earlier/later registered index orientation does not establish time, causality or independent replications.

## Public inputs

Obtain these four files from the [committed parent package](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/d5cb9203ed59718125827fd27adc426e14cac9c7/evaluation-results/hbq-historical-leaf-repeatability-v1), keeping their original filenames. No private source files or original native runs are needed.

| File | Bytes | SHA256 |
|---|---:|---|
| result.json | 16,349 | cfdf3819e97a5b1ed712b7ab245d7b16fd8aee202d6a065eefc0464aba6cf178 |
| profile.json | 4,805 | f1f62383fcdc6e9727ac51216031493a03a6a5e2d90d7a40d348ce7ed50f8b71 |
| execution.json | 1,508 | 2ca97feb4598f023ad79ff18ac69317f852d23acbbee5c5c951634c3c6eab239 |
| source.py | 13,511 | 604ac6a59b1168d927480237419d3991edc5f365c1d008db133c482e85e11a3f |

The producer source.py is hashed as public provenance, never imported or executed. The analyzer follows no nested private evidence locator. The earlier source.py pin inside the parent's profile.evidence_pins is a different byte-checkpoint dependency; it is not substituted for the public metric producer.

The parent completed its analysis and independent saved-label readback. This descendant verifies that public result/profile/source/completion commitments bind together. It inherits the historical evidence; it does not replay native admission or authenticate a past backend.

## Reproduction

Keep analyze.py, protocol.json and test_invented.py together in a writable directory outside the public-input package. Both command arguments below are absolute paths supplied by the person running the analysis; these placeholders contain no machine-specific locator.

    python -B analyze.py \
      --public-package <ABSOLUTE_PUBLIC_PARENT_PACKAGE_DIRECTORY> \
      --output <ABSOLUTE_THIS_CODE_DIRECTORY>/run-01

The backslash above is POSIX shell line continuation; the same command can be entered on one line in any shell. The output must be a fresh direct child of this code directory. The analyzer rejects existing output directories, links/reparse paths, changed inputs, inconsistent count evidence and overlapping input/output scopes. It rechecks captured source bytes before writing, but does not claim an atomic filesystem snapshot.

Outputs are report.json, exact protocol.json and analyze.py snapshots, followed by terminal.json. Writes are exclusive and fsync/readback checked. A failed partial output is preserved; use a new directory rather than overwriting it. Terminal completion is required before interpreting a report.

    python -B test_invented.py

The invented checks read no public or private research inputs. Known examples isolate a composition-only difference and a retention-only difference, exercise orientation invariance and absent-state/constant-margin nulls, and reject inconsistent observed/prevalence/count evidence. These checks establish arithmetic behavior, not validity of historical judgments.

## Evidence limits

The parent has six original and five later items, five registered repeats per item, and different rubric versions and prompt groups. State frequency, item composition and rubric version change together. The two cohort rows and eleven per-item context rows reuse the same observations; they are not thirteen independent samples. Pair comparisons share outputs, questions, items and prompts. No confidence interval, significance test or causal version effect is provided.

State agreement is not correctness, human alignment, literary quality or score-effective stability. NO, YES, NOT_APPLICABLE and CANNOT_ASSESS retain heterogeneous leaf meanings. No comparator four-state result, current-model repeatability, interendpoint superiority, candidate promotion or independent confirmation follows. A composition/retention decomposition is an arithmetic description of this finite historical panel, not an identified causal mechanism.

This package changes no canonical score, rubric, historical evidence, model/provider setting, source term or publication permission.
