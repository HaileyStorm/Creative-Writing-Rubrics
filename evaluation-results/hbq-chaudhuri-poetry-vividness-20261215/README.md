# Poetry imagery: matched reader comparison

On 25 short English poems, a direct vividness rating agreed with the ordering of existing readers' mean vividness ratings more often than the six-leaf CWR image-and-language score. The predeclared practical screen passed. This is a construct-specific development result, not proof that the full rubric is inferior or that a release candidate is validated.

Each method received the same extracted poem body and title. Predictions were frozen after the original run completed and all 50 native receipts were replayed; only then were reader values projected. All 25 planned poems have both model scores and eligible reader means. Of 300 possible pairs, one reader-mean tie is excluded. Tied model scores receive half credit.

| Method | Agree / oppose / tie | Credit on 299 strict pairs |
| --- | ---: | ---: |
| CWR image-and-language score | 61 / 88 / 150 | 0.4548 |
| Direct 1–7 vividness | 192 / 47 / 60 | 0.7425 |
| Word count | 210 / 84 / 5 | 0.7107 |
| Source DSI, higher assumed more vivid | 129 / 114 / 56 | 0.5251 |
| Source lexical diversity, higher assumed more vivid | 77 / 212 / 10 | 0.2742 |

Direct minus CWR is +0.2876 and direct minus length is +0.0318; the frozen screen required at least 20 poems and 100 strict pairs, direct minus CWR at least +0.05, and direct no worse than length. A 2,000-draw poem bootstrap for direct minus CWR gives a conditional 95% percentile range of +0.1434 to +0.4201. It resamples the observed poems and conditions on their observed reader means; pairs share poems and the same readers rated multiple poems. It is not a population or reader-sampling confidence guarantee. DSI and lexical-diversity values were exposed during source review and their direction as vividness measures was not validated; they are descriptive, post-exposure controls.

The CWR image score has four distinct values and reaches its exact and near ceiling on 17/25 poems; none reaches its floor. Direct has five distinct values and no exact or near endpoint scores. Outer 10% means at or within 10% of the range on each method's own scale. All CWR image scores report full assessment coverage, which is separate from discriminating power. These distributions and the many CWR ties show saturation in this panel; they do not establish why it occurs or that the direct judge is calibrated.

The source workbook has 96 participant keys and 25 poem keys, but two participant–poem keys are duplicated and two are missing. Both rows of each duplicated key were excluded; one poem has 92 valid singleton ratings and the other 24 have 96 each. No participant identifiers, individual ratings, poem texts or model responses are published. The authors' paper and source metadata, including titles, first lines and lexical statistics, were already seen; historical poem display and previous exposure are not fully established. Reader ratings are not expert judgments, and title-bearing, separate model evaluations do not reproduce the human procedure. The material's hosted-use rights and historical presentation were not independently established. This is neither an independent-confirmation cohort nor a general whole-work ranking.

The [source and preregistered protocol](../hbq-chaudhuri-poetry-source-v1/README.md) describe extraction and selection. [analysis-v1.json](analysis-v1.json) contains only aggregate results and input commitments. With the retained private prediction freeze, reference projection and lexical baseline alongside [analyze.py](analyze.py), run it with their exact hashes shown in the aggregate. A separately written [recount](independent_recount.py) independently reproduces each pair partition from those same private inputs. Neither reproducer contacts a provider. A successful local receipt replay establishes the recorded execution and output bindings, not independent provider-backend identity or remote settlement.

## Reader-level comparison

The same frozen predictions can also be compared with each reader separately. After excluding both rows of the two duplicate participant–poem keys, there are 2,396 valid ratings from 96 reader keys on the 25 poems. For each reader, the comparison excludes that reader's tied ratings and gives tied predictions half credit. The 21,685 strict reader–pair slots share poems and readers; another 7,019 slots are reader ties. The table averages each reader's pair credit equally.

| Prediction for a reader | Equal-reader pair credit | Prediction ties on strict slots |
| --- | ---: | ---: |
| Six-leaf CWR image score | 0.4919 | 10,958 |
| Direct vividness | 0.6513 | 4,167 |
| Word count | 0.6246 | 347 |
| Mean of the other available readers | 0.6809 | 99 |

The peer comparison uses roughly 91–95 other ratings per poem, so it is neither a single-reader comparison nor a human ceiling. Direct minus peer equal-reader credit is −0.0297; a 2,000-draw reader bootstrap gives a conditional 95% interval of −0.0435 to −0.0154. This resamples readers while conditioning on the fixed poems and observed peer means, which overlap across readers; it does not establish population generalization. Against the individual 1–7 ratings, mean absolute errors are 1.315 for direct, 1.158 for peer mean and 1.437 for a constant 4. These differ from errors against poem means and do not establish individual-reader calibration.

This is a post-hoc analysis of the same previously exposed development study, with different model and human presentation. It does not add readers or model calls. The [aggregate](reader-level-v1.json), [reproducer](reader_level_v1.py) and [separate pooled recount](reader_level_recount.py) use the original workbook and frozen predictions privately; none outputs participant keys, individual ratings or poem text.
## Post-hoc absolute error

On the same 25 poems, the direct 1–7 judgments differ from the readers' mean ratings by **0.745 points on average**; a constant midpoint of 4 differs by 0.883 points. Their mean signed errors (model or constant minus reader mean) are −0.204 and −0.724, respectively. Direct minus midpoint mean absolute error is −0.1375 points; a 2,000-draw poem bootstrap gives a conditional 95% percentile interval of −0.4075 to +0.1533. This resamples poems while treating the observed reader means as fixed; it is not a population or reader-sampling guarantee. These estimates are post hoc on previously exposed development data and do not establish calibrated individual-reader predictions.

For a descriptive scale comparison only, linearly mapping the CWR score from 0–100 to 1–7 gives mean absolute error 1.857 and mean signed error +1.846. This mapping is arbitrary: CWR is not a 1–7 reader-vividness instrument, so the result is not evidence that its own scale is miscalibrated. Historical human display and model context also differ. The [aggregate](calibration-v1.json) and [reproducer](calibration_v1.py) use the existing frozen private predictions and reader means; no model contact or individual-rating publication is involved.
## Saved-criterion diagnostic

A post-hoc analysis of the same saved verdicts shows that the concrete-image question was YES for 23 poems and not applicable for two; the image-relation question was YES for 24 and not applicable for one. On the 24 poems with at least one of these questions assessed, their original-weight two-question projection therefore has the same top score for every poem and ties all 275 strict-reference pairs. On these same pairs its credit is 0.5000, the six-question score is 0.4618, and direct vividness is 0.7236. This projection uses judgments made in the original six-question batch; it is not evidence that a standalone two-question prompt behaves the same way.

Compression was YES for all 25, diction YES for 24 and NO for one, figurative language YES for 23, NO for one and not applicable for one, and no-cliché YES for 18 and NO for seven. Constant positive verdicts do not prove the judgments were wrong. A post-hoc projection using the model's self-reported confidence yields 0.5418 credit on all 299 strict pairs, versus 0.4548 canonical and 0.7425 direct. It removes score ties but remains well below direct; confidence is not calibrated and this does not establish an improved rubric. All these contrasts were chosen after seeing the same reader outcomes, reuse dependent poems and readers, and require fresh testing. [Aggregate](criterion-diagnostic-v1.json) and [reproducer](criterion_diagnostic.py) use the retained frozen predictions, score files and reader means without model calls.

## Direct vividness versus length

On the same 299 strict reader-mean pairs, the direct rating and word count pointed in the same direction on 182 pairs; both agreed with the reader mean on 157 and opposed it on 25. They pointed in opposite directions on 54 pairs: direct agreed on 32 and length on 22. Direct tied on 58 pairs where length did not, length tied on three where direct did not, and both tied on two. These strata are selected by the methods' predictions and are descriptive, not independent test sets.

Across all pairs the direct-minus-length credit difference is +0.0318. A 2,000-draw poem bootstrap gives a conditional 95% interval of −0.1010 to +0.1533, treating the observed reader means as fixed. This exposed, post-hoc panel is compatible with an advantage for either method; it does not establish that the direct judge adds predictive value beyond the strong length control in new data. Pairs share poems and readers; model and human presentation differed. No new reader data or model calls were needed. [Aggregate](direct-length-disagreement-v1.json) and [reproducer](direct_length_disagreement_v1.py) use the original private prediction and reference files identified by hash, and do not emit texts, individual ratings, or participant identities.

## Synthetic edit sensitivity

A separate, small controlled diagnostic used two newly authored event families, each with a plain and a deliberately more sensory rewrite. All four poems received the existing six-question CWR image-and-language batch and the direct 1–7 vividness question; all eight first-attempt arms completed. Both methods scored the intended sensory rewrite higher in **2/2** families. The CWR increases ranged from 21.0526 to 22.6974 points on its 0–100 scale; direct vividness increased by two to three points on its 1–7 scale.

Both image-specific criteria, concrete imagery and image relationships, were **YES for all four versions**. The observed CWR score changes coincided instead with changes in diction, figurative-language applicability and the no-cliché criterion; compression remained YES. This gives a concrete example of score sensitivity while the two imagery leaves remain constant. It does not show that those leaves were wrong: a simple concrete image or relationship can meet a binary criterion even when a rewrite is more vivid.

The same experimenter authored the two pairs and specified the expected direction; the rewrites change wording, length and details as well as sensory content. There are no human ratings, independent authors, repeated judgments or statistical estimates. These two artificial pairs cannot establish causal attribution, human preference, generalization or an improved rubric. The existing runner checked the recorded Sol/high tools-off receipt path; no independent provider-backend identity or physical send count is claimed.

[Aggregate](synthetic-imagery-edits.json) · [Aggregate projector](project_synthetic_edits.py). The projector requires the retained private, hash-bound analysis and emits no poem text or individual responses; it does not independently replay provider execution.

## What differentiates the saved scores?

The no-cliché criterion was marked NO in seven of the 25 saved six-question assessments; six of those seven have no other NO. In a post-hoc arithmetic projection that removes that criterion while holding every other saved verdict and original weight fixed, **23 of 25 poems score 100 and two score 80** on the remaining assessed criteria. The original six-question score has 149 strict orderings among all 300 poem pairs; the projection has 46. Of the original strict orderings, 103 become ties and six reverse. These are model-score comparisons across all pairs, including the one reader-mean tie, not reader-alignment counts.

This clarifies how a general style criterion contributes much of this panel's available score variation even though the two imagery criteria were positive whenever assessed. It does not establish that any verdict is incorrect, that no-cliché should be removed, or that the arithmetic projection would behave like a separately prompted judge. The new score is a different construct and no reader reference was opened for this calculation. These are the same 25 selected poems and saved model outputs, not independent validation. The [aggregate](criterion-variation-v1.json) and [reproducer](criterion_variation.py) read the hash-bound private prediction and score files and emit no poem or reader data; run `python criterion_variation.py --study-root <retained-study-root> --output <new-output.json>`.

## Reader-alignment sensitivity to the no-cliché criterion

On the same **299 strict reader-mean pairs** from these 25 poems, the original six-question score earns 0.4548 half-tie credit and the post-hoc score excluding no-cliché earns 0.4666; direct vividness earns 0.7425. The projection minus original difference is +0.0117. The projection ties 253 pairs, versus 150 for the original and 60 for direct, so its small apparent gain accompanies a substantial loss of discrimination. One reader-mean tie is excluded from all three methods.

A 2,000-draw poem bootstrap gives a conditional 95% percentile interval of [−0.1159, +0.1359] for projection minus original. It resamples the selected poems while treating their observed reader means as fixed; common readers and reference uncertainty are not separately resampled. The data and criterion choice were already exposed, and the scores reuse the same saved judgments rather than a new judge. No-cliché and reader vividness are different constructs. This sensitivity does not establish a reliable improvement, a wrong criterion judgment, or a reason to change the production rubric. The [aggregate](cliche-alignment-v1.json) and [reproducer](cliche_alignment.py) use the retained hash-bound private scores and reader means; they emit no poem text or individual ratings. Run `python cliche_alignment.py --study-root <retained-study-root> --output <new-output.json>`.

## Does the imagery advantage on conflicting rankings transfer?

**No.** In the [earlier 11-poem study](../hbq-poetry-vividness-pilot-20261214/README.md#do-the-scores-separate-imagery-from-aesthetic-appeal),
confidence beat direct vividness when reader imagery and appeal rankings
opposed each other, but trailed when they agreed. On Chaudhuri it
trailed in **both** groups. The [frozen test](SPECIFICITY.md) required
both directions, not merely a smaller loss in one group.

| Reader means | Pairs | Canonical | Confidence | Direct vividness | Words | Confidence − direct [95% range] |
|---|---:|---:|---:|---:|---:|---:|
| Opposite | 84 | .577 | .679 | .762 | .815 | −.083 [−.347, +.132] |
| Same order | 213 | .404 | .484 | .735 | .671 | −.251 [−.448, −.041] |
| All strict on both | 297 | .453 | .539 | .742 | .712 | −.204 [−.365, −.039] |

Credit against **vividness** is 1 for agreement, ½ for a tie, 0 for
reversal. Against **appeal** on the same 297 pairs, credits were .409,
.438, .594 and .534 respectively. Model ties were 149, 0, 59 and 5.
Confidence made more distinctions but still lost to direct. Word count
led only on the outcome-selected opposing subset. Neither subset can
be selected before observing readers. No comparable appeal-specific
prediction or independent repeat grade was available.

The difference between the two confidence-minus-direct gaps was
+.168 [−.179, +.435]. One poem participated in 12 opposing pairs.
The 95% ranges are paired percentiles over 5,000 joint poem and reader
draws. Membership was recomputed on every draw; none was undefined.
Pairs and ratings share poems and readers. These ranges describe
sensitivity on this sample, not independent trials.

### Within the same reader

Of 28,800 possible reader–pair slots, 28,704 had both ratings for both
poems and 16,622 were strict on both dimensions. The same reader
ordered the poems oppositely in 4,395 slots. Giving the 94 contributing
readers equal weight, vividness credit was .560 canonical, .624
confidence, .687 direct and .677 words. Pooling slots instead gave
.542, .605, .682 and .687. Neither weighting reproduces the earlier
confidence lead. These are differences between two questions, not
repeatability estimates.

All 25 poems qualified. After excluding the four duplicated-key rows
and retaining two absent keys as missing, 2,396 ratings per dimension
were valid. Three of 300 pairs tied on at least one mean, versus one
when only vividness was used. Run `python -B specificity.py PRIVATE_STUDY_ROOT`
with NumPy to reproduce the [aggregate](specificity.json) from the
pinned workbook, predictions, criterion scores and original vividness
projection. Partitions list matches, ties and reversals. A separate
fraction-based recount matched the two strata and equal-reader credits.

The test was [published before this appeal analysis](https://github.com/HaileyStorm/Creative-Writing-Rubrics/commit/0777341a8da9bef9f896ab631dcf84495aa90569).
Vividness results were already known. This is secondary evidence on
a different source, not untouched confirmation. Aesthetic appeal is
a whole-poem judgment, not the effect of one image.
