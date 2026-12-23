# Poetry imagery: Porter–Machery comparison

A [later lexical comparison](../hbq-poetry-perceptual-strength-20261223/README.md)
keeps these original no-information results separate from two additional
reader groups told different authorship information. The original screen
and its failure below are unchanged.

The direct vividness rating ranked these ten poems closer to their readers' average imagery ratings than the six-question CWR image diagnostic did, but worse than simple word count. The predeclared screen therefore **failed**. This small, exposure-qualified development comparison does not validate a candidate or establish full-rubric performance.

The 2024 [study](https://doi.org/10.1038/s41598-024-76900-1) and its [source project](https://osf.io/by4cg/) contain ten poems assessed by readers under three authorship-framing conditions. This comparison uses the 230 readers told nothing about authorship: all ten poems had 230 valid ratings. Readers rated imagery generally on a 1–7 scale; the direct model question asks specifically about vividness. They are related, not identical, constructs.

The full set of ten poems was selected and the analysis rule fixed before interpreting individual imagery ratings. Twenty separate Sol/high, tools-disabled judgments completed in the original run: the six-question CWR image-and-language diagnostic and the direct 1–7 vividness prompt for each poem. All 20 recorded native receipts were replayed and predictions frozen before projecting reader means. Word count is a simple control. A receipt replay establishes the retained execution and output bindings, not independent backend authentication. No title or author was shown in the reference task; the model's required title was the neutral string `Poem`.

All 10/10 poems had both predictions and a reference mean. No reader means tied, so all 45 possible pairs were eligible. Correct ordering receives one point; a model tie receives half a point.

| Method | Agree / oppose / tie | Pair credit |
| --- | ---: | ---: |
| CWR six-question image diagnostic | 8 / 30 / 7 | 0.2556 |
| Direct vividness | 13 / 25 / 7 | 0.3667 |
| Word count | 21 / 24 / 0 | 0.4667 |

Direct minus CWR was +0.1111; direct minus word count was −0.1000. The predeclared screen required at least eight matched poems and 20 strict pairs, a direct advantage of at least +0.05 over CWR, and direct no worse than word count. The first two conditions were met and the last was not. A fixed-seed, 2,000-draw poem bootstrap gave conditional 95% percentile ranges of [−0.1098, +0.3375] for direct minus CWR and [−0.3816, +0.1282] for direct minus word count. The intervals condition on the observed reader means; they do not capture reader sampling uncertainty. The pairs share poems and the same readers assessed multiple poems.

CWR produced five distinct scores and reached its exact and near ceiling on 3/10 poems; direct produced five distinct scores and no exact or near endpoints. Neither reached a floor. Near means the outer 10% of each method's own range. These counts do not establish calibration or explain the ordering results.

The authors' aggregate authorship outcomes and survey authorship labels were visible before input selection, though individual imagery values were not interpreted until the prediction freeze. All ten poems were used rather than selected by those outcomes. Reader and model presentation differ, participants and poems recur, model familiarity and historical overlaps are unknown, and the public source does not by itself establish rights in third-party poems. This is not untouched independent confirmation. The source CSV was decoded to check identity and condition before the freeze; only afterward were individual imagery values interpreted. No poem text, participant identifier, individual rating or model response is published here.

[Aggregate results](analysis-v1.json) record the exact frozen prediction and reference commitments. Given those private projections, [the analyzer](analyze_v1.py) reproduces the aggregate and [the independent recount](independent_recount_v1.py) verifies each method's pair partition. [The reference projector](project_reference_v1.py) specifies the source, condition and exclusions; it requires the retained private study data and completed prediction freeze. None of these reproduction steps contacts a provider. [Source structure and original protocol](../hbq-porter-machery-poetry-source-v1/README.md) document selection and the correct response-ID mapping.
