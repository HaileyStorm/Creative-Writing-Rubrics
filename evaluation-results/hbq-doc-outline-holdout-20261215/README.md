# Standalone outline-planning follow-up

This is a planned same-source development follow-up to the [plot-outline pilot](../hbq-doc-plot-preference-20261215/README.md). It will compare the [experimental standalone outline bundle](../../examples/experimental-outline-planning/README.md) with a direct pairwise judge in both presentation orders and a longer-outline control, using new selected pairs from the same source's single-reader plot-interest judgments.

The [design](DESIGN-v1.md) was fixed before reading the selected human answers or making this follow-up's model requests. It reserves 24 different premise/outline pairs after the 16 earlier selected pairs, including the failed earlier pair. It specifies coverage, missingness, order disagreement, a modest feasibility screen and outcome reporting. Earlier source-wide findings and the pilot's outcomes were already known; readers may overlap, and model-training or other historical exposure is not ruled out. This is not independent-source confirmation or proof of product improvement.

## Collection stopped

The first collection attempt stopped on the first outline of the first pair when its third grading batch timed out. Two earlier batches had accepted records; no complete outline or pair was available for comparison. The saved event stream includes a completed model turn, but the grading process did not exit successfully and the third batch was not admitted. The attempted request remains held and will not be resent.

**Result: 0 of 24 pairs completed; the predefined feasibility screen cannot be assessed.** No selected human answers were opened, and no model-to-reader accuracy or other comparative finding is available from this attempt. The other 23 planned pairs were not reached. A continuation, if undertaken, must preserve the failed pair and report its missingness rather than rewrite the original attempt.

The original source outlines, prompts, individual responses and ratings remain private. The exact selected inputs, request plan and failure evidence are retained locally.

Windows power-event timestamps show two Modern Standby intervals overlapping the timed-out batch, including a lid-triggered entry. This is a plausible contributing circumstance, not proof of the cause.

## Prespecified continuation

A separate continuation is prepared for the original pairs 2–24 only: 23 pairs and 230 planned single-attempt requests. It excludes the entire first pair and preserves the failed request and all earlier evidence. It retains the original model, inputs, scoring, comparator, analysis rules and thresholds, including the 18-of-24 eligibility requirement; missingness remains 1/24 even if every remaining pair completes. No selected reader answers or comparative results were used to select this continuation. The continuation plan was recorded before these new requests; it is not an independent-source study.

Private continuation specification SHA-256: `2c7813436508bca2ddf89de0b4b07eaf910fb2656c3dfecf730ee466fb9ad6d7`.

Frozen private selection SHA-256: `ae03cb5bc2a3a72435dd85e7e4aebaa69d8f164e2293c948a7b811649702d420`. Prepared request plan SHA-256: `5bd61cbd95e99416ec5de1bfc030e37d73efc8fb0807238143215d97c6ad1a08`. Published experimental bundle SHA-256: `d693b1f5549b3e1c3b42c471af5fe246e8f7d3ff0236ba078eca89e0a447535e`. The original 16-pair selection was reproduced and excluded before this reserve was created.

## Incomplete continuation fallback

After the continuation began, and before inspecting its predictions or selected reader answers for this amendment, we prepared an exploratory fallback for a stopped run. If the original worker joins with a failure, completed pairs may be verified and frozen before their selected reader answers are opened; the unfinished pair and held requests remain excluded. Any such report will show the original 24-pair denominator, missing pairs, matched comparisons and ties. It will not evaluate the original feasibility screen or present the partial prefix as confirmation. If the run completes, the original full-run analysis remains the planned analysis.
