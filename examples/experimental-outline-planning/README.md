# Experimental outline-planning bundle

This optional bundle is a research starting point for a single plot outline and its premise when the intended form and length are not specified. It selects existing task/scope, skeleton, causal-plot and character-arc questions. It omits the skeleton's intended-form/length proportion question and the full bundle's audience, prose pacing, holistic and project-fidelity domains. It has no penalty modules. These omissions do not mean the missing qualities are unimportant, and this is not a complete outline-quality or reader-interest score.

The bundle is deliberately separate from the default catalog: it is used only when a caller explicitly supplies this file. It does not modify `default.coarse_outline`, historical scores or automatic routing. Do not use it when the task supplies a meaningful form or length requirement; use a suitable full or custom evaluation instead.

From the repository root, compile it with the normal CLI:

```bash
cwr --bundles examples/experimental-outline-planning/bundles.json compile experimental.unspecified_outline_planning_v1 -o outline-packet.json
```

The regular scorer can reallocate points from an entirely inactive domain. **`SCORED` alone therefore does not establish that all four domains were assessed.** The exploratory comparison below required each of the four domains to be active, valid hard gates and at least 0.90 weighted coverage. Inspect the individual domain coverage, applicability and evidence before interpreting any score. The 0.90 threshold is an operational convention, not a calibrated measure of reliability.

For this specific experimental bundle, the optional interpreter applies that reported-field rule to an existing score report:

```bash
python -m hbqrs.experimental_outline_planning outline-score.json
```

It returns `eligible: true` and the reported score only when the report is `SCORED`, hard gates are valid, reported coverage is at least 0.90, and all four expected domains are active with observed scores. Otherwise it returns `eligible: false`, a null score and reasons. It refuses a different bundle version or unexpected domain structure. The input hash identifies the file examined; the interpreter does not authenticate the report, check that the outline lacks a supplied length or form requirement, or validate the quality of evidence. It does not change the canonical score or any historical result.

The bundle follows a post-hoc projection of existing full-rubric judgments. On 30 selected short outlines the projection was available on 22; on only two strict reader-preference pairs with an order-consistent direct comparison, both methods agreed with the reader. Those counts are too small to establish an advantage. A subsequent [standalone-prompt follow-up](../../evaluation-results/hbq-doc-outline-holdout-20261215/README.md#continuation-result) completed 23 of 24 planned pairs; 11 pairs had two eligible bundle scores and only five had a strict reader preference and an order-consistent direct judgment. The prespecified coverage and common-pair minimum was not met, so the result was insufficient. The prompt has now been exercised separately, but the bundle has not been validated on an independent human-reference cohort or shown to improve alignment, cross-form validity or revision utility. See also the [earlier development study](../../evaluation-results/hbq-doc-plot-preference-20261215/README.md).

The default bundle and previously saved reports remain the appropriate source for their original evaluation. This example is not a new release or a replacement for the canonical rubric. Retain the exact bundle, task contract and input provenance for any separate experiment.
