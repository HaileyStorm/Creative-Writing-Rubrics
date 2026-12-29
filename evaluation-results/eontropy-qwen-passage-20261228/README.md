# Passage • longer stories and reader judgments

Use the [original registry and licenses](../eontropy-qwen-grading-bank-20261228/SOURCES.md) for the exact 46 source works. The candidate pool includes 30 English stories by O. Henry, Kate Chopin and H. G. Wells, with separate works matched within author to 5.5% in length. Standard Ebooks identifies the originals as public domain in the US and offers its edition contributions under CC0. The other 16 are [PsychDepth](https://github.com/PlusLabNLP/psychdepth/tree/dcdbb4fa2ae63fc347cd0164c9603dd2461380fa) model-written stories from three existing development premises, [MIT](../eontropy-qwen-grading-bank-20261228/PSYCHDEPTH-LICENSE.txt). The reader judgments on these stories concern five distinct traits.

The data follow [Library](../eontropy-qwen-library-20261228/README.md). Join by work digest. Only fully covered scored reports with a direct response are released. The stats record any omissions. Each Qwen4 report has six evidence-first rubric replies and one separate direct impression. These are weak imitation labels. Run verify.py beside the previous supplements to check source and reply integrity.

The comparison is retrospective. The frozen Single endpoint did not use these Qwen labels in its fit. Earlier readers could have encountered the works. The historical Sol High observations use HBQ-RS 1.2.1 with local report provenance and no independent remote attestation. Comparisons are by exact story and brief. The historical rubric may differ. Five human ratings per trait and work are averaged within that trait only. Comparisons share stories and premises. Pairs are not individual reader ballots. The same-author controls have no human preference target. Scalar errors and wrong-choice regret use reference units. Reference ties are omitted from directional accuracy and abstentions count for half the gap in regret. No private reader identities or training weights are included.

## Findings

All 46 submissions scored at full coverage. The 322 local calls used 1,516,780 input tokens, including 166,144 cached tokens, and 142,188 output tokens. The worker took 625 seconds including startup. The 8,188 decisions comprised 5,824 yes, 1,753 no and 611 inapplicable. Each section shares an evidence summary. An inapplicable answer carries no signed target. Keep the self-reported confidence and direct-impression flags separate from verified accuracy.

The historical Sol High reports exceeded the Qwen engine score on **all 16 PsychDepth stories**. The median Qwen-minus-Sol gap was −26.80 points. For each of three premises, we estimated the mean signed difference on the other two, then subtracted it from each prediction on the excluded premise. The constant control predicted the mean historical Sol score on the other two premises. The [development diagnostic](calibration.json) leaves the released grades untouched.

| Estimate of historical Sol score | Raw MAE | MAE after group-excluded offset |
| --- | ---: | ---: |
| Qwen engine score | 26.91 | 4.08 |
| Frozen Library Single reader | 11.16 | 13.39 |
| Qwen direct impression | 37.50 | 16.76 |
| Other-premise mean | 8.59 | — |

This offset cannot change ordering within a premise. It was checked on just three premises from one source, across rubric versions. On 36 within-premise comparisons, Qwen agreed with Sol on 26, Single on 24 and the longer-text rule on 20. Among nine pairs within 10% in word count, Qwen and Single each agreed on six. Only two pairs shared a generator. For human engagement, Qwen and Single each agreed on 19 of 35 decisive comparisons, versus 22 for length alone. Agreement with one historical judge does not establish human preference.

On 30 published stories of 2,574 to 4,663 words, observed Qwen scores ranged from 93.52 to 99.83. Single reproduced them with 0.96 points of mean absolute error. Of 15 within-author pairs, four tied. Single recovered seven of eleven remaining directions and length recovered six. The separate direct read gave zero on eight stories. Those responses remain visible for diagnosis and are excluded from fit targets. Applying the PsychDepth adjustment to these near-ceiling scores would be unjustified.

For exact per-source results see [stats.json](stats.json). These timing and agreement results apply to this development batch. No new remote reviewers, score corrections or deployment changes were used.
