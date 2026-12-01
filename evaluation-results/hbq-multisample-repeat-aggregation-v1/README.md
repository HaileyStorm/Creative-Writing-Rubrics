# Retrospective repeat-aggregation summaries

This provider-free implementation describes aggregation across the five retained repeat positions of the historical six-arm development panel. It stages a reproducible method, not public research inputs or observed results. It creates no new votes, labels, native acceptance, promotion decision or confirmation evidence.

The implementation executes the exact reviewed public reader `hbq-multisample-human-direction-v1/analyze.py` (SHA256 `4c4aab65fc660862597efda95d518f48710e613c7b9f80e29b48ad49feb05fb5`) and its exact profile (SHA256 `d1e9d5cc3432f5edaeba63f2c4d74fba0dac87364f26ad8f3f1bc08f123c8767`). It executes captured bytes rather than reopening the reader for execution. That reader pins its floor helper, profiles, lexical projector and source files; checks the saved source/reference bindings; and selectively projects scalar scores, item/prompt identities and the already-opened human aggregate. Its original diagnostic, floor calculation, provider/native replay, source prose, model responses and raw human rating decoding are not run here.

## Method

The original six-item and later five-item cohorts remain disjoint. All six arms use identical cohort membership and exactly five saved scalar repeats per item. No cohort pooling, affected-item filtering, imputation, replacement or outcome-dependent selection is allowed. Saved scalar/mean/tie arithmetic uses exact `Fraction` values supplied by the pinned reader.

For each cohort, arm and k from1 through5, enumerate every k-element subset of repeat positions. The same subset is used for every item and arm. Its subset-mean score is compared with the retained human aggregate using Spearman correlation with average tied ranks. A constant ranked variable produces an undefined correlation (`null`), not zero. The subset counts are5/10/10/5/1. Each row reports defined/undefined counts and the mean/minimum/maximum of defined correlations, correct-direction rates on strict human-aggregate pairs and model-tie counts on those pairs. Rates retain model ties in their denominator; a zero strict-reference denominator remains undefined.

Comparator-minus-HBQ correlations are subtracted within the exact same cohort, k and repeat-position subset before summarizing. If either correlation is undefined, that paired difference is undefined; this is not subtraction of separately filtered means. Six arms × two cohorts × five k values produce60 summary rows, and five comparators × two cohorts × five k values produce50 paired-contrast rows. These are design dimensions, not new observations or votes. Individual item identities, prompts, scores and human targets are not emitted in the aggregate report.

The repeats and their subsets overlap: the resulting ranges/distributions describe this finite retained panel and are not confidence intervals, independent replications or an optimized repeat count. A common logical repeat index does not establish synchronized independent trials. Pairs share items/prompts, most comparisons cross originating prompts, and the reference is the inherited `human_overall` composite rather than observed pairwise human ballots. Rubric version and item composition change jointly across cohorts; no causal version effect is identified. Historical compact/holistic genre-applicability limits and native/model/tool qualifications remain inherited. This is already exposed retrospective development, not unused confirmation.

## Authorized retained-input execution

```shell
python -B evaluation-results/hbq-multisample-repeat-aggregation-v1/analyze.py \
  --source-root <authorized-pinned-consolidated-source-directory> \
  --frozen-contract <authorized-original-frozen-contract.json> \
  --output-root <fresh-owned-directory-outside-repository-and-inputs>
```

The original frozen provenance constrains the resolved frozen-contract path as well as its bytes. Merely relocating byte-identical files or replacing a locator is not supported regeneration. Original sources are not included in this public package. Full regeneration therefore requires authorized retained source files and the original source-bound provenance; no portable data availability, cross-host identity or user-identical reproduction is asserted. Do not weaken the reader or rewrite provenance to make an arbitrary local copy pass. The command decodes already-opened aggregate references; source access and exposure authorization remain the owning research task's responsibility.

The output must be fresh and outside the repository and input trees. Reader/dependency/input bytes are rechecked before create-only output, with fsync/readback for report, implementation, exact reader profile and terminal. Failure leaves evidence rather than overwriting an existing output. The output includes implementation/reader/profile/source commitments,60 rows and50 contrasts but no private locators or item-level values. Input readback is a bounded check, not an atomic filesystem snapshot or source authentication.

The staged behavioral tests use only invented values and the exact public direction-table helper. They exercise common subset geometry, tied/undefined behavior, same-subset comparator pairing, disjoint membership, input mutation and exclusive output. No real references, observed aggregate results, provider calls or ratings are needed for those tests. Historical analyses and receipt meanings remain unchanged; this separately named policy does not relabel prior output as newly executed evidence.
