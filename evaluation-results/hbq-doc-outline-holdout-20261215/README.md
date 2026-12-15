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

## Continuation result

The continuation completed **23 of 24 planned pairs**; the interrupted first
pair remains excluded. All 230 saved continuation request receipts were replayed
and predictions frozen before the 23 selected reader answers were projected.
The original command session joined with exit code zero. These are local receipt
and process observations, not proof of provider backend identity or settlement.

Only **11 pairs** had two eligible standalone-bundle scores. Eligibility required
`SCORED`, a valid hard gate, at least 0.9 coverage and all four domains active.
Among the 46 completed outlines, 30 individual scores met those rules. The
single-reader interest question distinguished 15 pairs and tied eight. Only
**five** strict-reader pairs had both eligible bundle scores and a consistent
two-order direct judgment. This falls short of the prespecified minimum of
18 eligible pairs and eight common strict pairs, so the screen is **insufficient**.

| Same five strict-reader pairs | Agree | Opposite | Pair credit |
| --- | ---: | ---: | ---: |
| Standalone bundle | 4 | 1 | 0.80 |
| Direct pair judge | 3 | 2 | 0.60 |
| Longer outline | 3 | 2 | 0.60 |

All three methods had zero ties on this matched subset. Across all available
strict-reader pairs, the bundle agreed on 5/7, the direct judge on 7/12, and
length on 9/15; those denominators differ and are not a head-to-head comparison.
Four of 23 direct judgments were inconsistent between presentation orders.
The bundle-minus-direct matched difference was +0.20, with a descriptive
5,000-draw pair-bootstrap interval of [0.00, 0.60]. Five pairs are too few for
a reliable performance conclusion, and resampling pairs does not account for
shared readers or other source dependence.

The source and task are the same as the earlier exploratory pilot; source-wide
findings were already known and reader overlap or model-training exposure cannot
be excluded. This is neither independent-source confirmation nor a reason to
promote the bundle. The failed original request remains held and was not resent.

The [aggregate](continuation-analysis-v1.json) and
[analysis source](analyze_continuation_v1.py) contain no individual outlines,
reader answers or model responses. Reproducing the analysis requires the
separately retained private frozen plan, predictions, references and design,
placed with the analysis source under their original filenames; the analysis
writes a new output exclusively. The aggregate and source do not independently
replay the native receipts or authenticate the source's reader annotations.


## Why coverage was insufficient

All 16 nonqualifying outlines had `PROVISIONAL` status because coverage was
below 0.90; all four domains were active on all 46 outlines. The character-arc
domain contained an unassessed question in 33 outlines, compared with 15 for
causality and seven for task/scope. These categories overlap.

The arc-rate question was `CANNOT_ASSESS` in **all 16 provisional outlines**
and 14 of the 30 eligible outlines. Two other arc questions were unassessed
in 10 or more provisional outlines: resistance (11) and end state (10). The
causality question about contrived outcomes was unassessed
in nine. An unassessed answer can be appropriate when the outline does not
contain the needed information; these counts do not establish a wrong judgment.

As a **post-hoc mathematical sensitivity**, suppose the rate-of-change
question's missing weight could be validly assessed, while every other saved
verdict stayed fixed. Ten of the 16 provisional outlines would meet the
coverage cutoff, and availability would rise from 11 to 18 of the 23 completed
pairs. Resolving *all* currently unassessed character-arc weight in the same
hypothetical would yield 46 of 46 outlines and 23 pairs. These are coverage
calculations only: no question has actually been reassessed, and they do not
show whether the information exists, which answer is correct, whether scores
or human alignment would improve, or whether the original feasibility screen
would pass. The held first pair is still missing. The practical next test is
whether an outline-specific arc question can be answered reliably from this
kind of input without treating absent evidence as a positive or negative fact.

The [aggregate](coverage-diagnosis-v1.json) and
[reproducer](coverage_diagnosis_v1.py) use the previously frozen, receipt-replayed
private predictions. They do not use reader answers and do not include outlines
or individual model responses. They do not independently reauthenticate those
receipts. Original outcomes and the 0.90 threshold remain unchanged.


## Arc pacing and causal preparation

The original bundle already asks whether major character turns follow from
experience, choice, revelation or consequence. Among the 30 outlines where
arc rate was `CANNOT_ASSESS`, that existing turns question was YES for 20,
NO for four and also `CANNOT_ASSESS` for six. Replacing the rate question
with a question about whether a change is causally prepared would therefore
largely duplicate a criterion already present. The [aggregate](arc-rate-overlap-v1.json)
and [reproducer](arc_rate_overlap_v1.py) use saved model verdicts, not reader
answers; they do not prove whether those verdicts are correct.

An independent agent reviewed four nonrandom completed outlines: the first two
with unassessed arc rate and the first two with assessed arc rate. Both
unassessed examples lacked a clear character transition. The assessed examples
provided a change and some preparation, but did not firmly establish how much
narrative time or space would be devoted to that change. This is a small agent
assessment, not human ground truth. It supports distinguishing *why* a change
occurs from *how its pace fits the planned scope*. A future supplemental
outline-specific pacing question could use stated beat or scene placement when
available and retain `CANNOT_ASSESS` for ambiguous changes or insufficient
placement. No model test has shown that this wording improves coverage,
reliability or human alignment, and it is not a replacement for the frozen
bundle or its results.
