# English fiction • second Qwen4 batch

This is an incremental release against the [first grading bank](../eontropy-qwen-grading-bank-20261228/README.md). Use its work registry, [source notices and edition links](../eontropy-qwen-grading-bank-20261228/SOURCES.md) and ordered criteria. This edition uses [the historical application revision](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b20dfadf5692b8f50306edab5caa8d0e8616ce56) and HBQ-RS 1.2.1. All 116 application files used locally matched the upstream tree when the batch started.

The additional 48 works span 111,019 words. They include 20 commissioned training-story prompts new to this two-batch series, 12 more public-domain works by four previously represented authors, and 16 fresh alternatives from eight previously represented WritingPreferenceBench prompts. One earlier probe collision in the queue was replaced with the longest unused eligible commissioned training story. These are new full readings, including cases that already had brief first-token screens.

## Records

* [Graded](graded.jsonl.gz) uses the parent work keys and masks. The Qwen4-only states are primary. Keep the mixed field separate. It replays the official score after substituting only validated signed Sol observations. No number is imputed for missing or inapplicable evidence. Never score sets by counting unmasked positions alone.
* [Raw answers](answers.jsonl.gz) includes six ordered section packets plus one separate direct impression for each released commissioned and public-domain item. Match the work key to the parent text. All reported sections require evidence first. A section observation can support more than one question. Eligibility for scoring does not establish that the observation is faithful. The uncapped mask excludes fields at their limit.
* [Independent development evidence](independent.json) contains only validated Sol High observations with verified quotation counts, masks and packet digests. [Contrast](contrast.json) links these to the local signs by zero-based record index. Model comparisons are distinct from human preferences. Study totals include the withheld fold. The release excludes individual judgments for six new works reserved for the decision experiment.
* [Aggregate statistics](stats.json) retain the source and human-ranking breakdown, costs and selected reviewer alignment. [Decision results](decision-study.json) give the frozen-split CPU experiment. Run `python3 verify.py` from this directory in a full checkout to verify hashes, answer mappings, sign masks and substitutions.

## Rights and provenance

For commissioning, see [Huot et al., Tell Me A Story](https://github.com/google-deepmind/tell_me_a_story/tree/e4910ea1d2bae82efcaf8ba9fde50ab3a419320e), © 2024 DeepMind Technologies Limited, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [notice](../eontropy-qwen-grading-bank-20261228/TMAS-NOTICE.txt). The edition records derive from the four Standard Ebooks sources listed in the parent notices. The edits consist of submission framing and added model judgments. [Ying et al., WritingPreferenceBench](https://github.com/WritingPreferenceBench/Writing-Preference-Bench/tree/c6ac5821582e77fb34d27f6b54aac937904ee112) uses [ODC BY 1.0](https://opendatacommons.org/licenses/by/1-0/). The WPB joins contain hashes and structured outcomes only. Individual WPB submissions, evidence text and vote records remain with the original source.

## What changed

The batch has **47 first full readings and one protocol repeat**. The earlier queue excluded the selected historical review cards but missed one unassigned full reading. The full archive join caught the overlap. [Earlier reading](protocol-replay.json) preserves the older Qwen row-format answers for that same commissioned work. Its observed score changed from 54.15 to 89.36 under the constrained protocol. Of 178 positions, 57 changed from failure to pass, seven from pass to failure, and five moved out of scope. Both protocols use the same questions. One changed protocol and one work cannot identify the better score.

The 48 new reports cover 8,544 question positions, with 7,041 passes, 1,023 failures and 480 inapplicable. All reports scored with complete applicable coverage. Two section explanations reached their field limit. Separate direct impressions hit that limit on 47 of 48 works and stayed out of fitting. The 336 requests took 622.4 seconds. All 161,024 reported cached input tokens came from direct requests. The six rubric packets per work had no measured cache savings.

| Source | Works | Pass | Fail | Inapplicable | Median observed score |
|---|---:|---:|---:|---:|---:|
| Commissioned fiction | 20 | 2,814 | 586 | 160 | 80.73 |
| Public-domain fiction | 12 | 1,984 | 24 | 128 | 99.32 |
| WPB comparisons | 16 | 2,243 | 413 | 192 | 73.28 |

The public files include 42 current reports with seven nested mixed replays, 182 returned messages and 14 validated independent development decisions. Complete owner-local records preserve six additional evaluation reports, all source joins, raw responses, and rejected attempts.

**Independent check.** Two separate blind Sol High packets covered 18 decisions. One response failed verbatim evidence validation. On the remaining 17, Qwen and Sol agreed on six passes and three failures. Sol passed seven Qwen failures and failed one Qwen pass. Of five fully signed opposing draft comparisons, Sol passed both drafts four times and confirmed the distinction once. There was no complete reversal to trigger the small Astra check. Selection deliberately targeted earlier disagreements, so this is an error analysis.

Using the previous selective observations outside each current prompt, the four-pseudo-observation correction for Qwen sign reduced Brier error from .386 to .185. Conditioning on both leaf and sign gave .280. Predicting all passes gave .235. On three previously unreviewed groups with nine signed decisions, those results were .454, .240, .337 and .333 respectively. The samples are small and selected. No correction replaced a raw observation. On the eight additional WPB pairs, local and mixed scores each selected five human winners, direct impressions selected four and length selected six. Only one pair was within 10% length.

## Faster decision model

The CPU experiment froze both protected UltraBERT readers and learned a 15,322-parameter head for pass direction, applicability, applicable module estimates and a separate observed-score estimate. It used 120 fixed full-batch updates, original Qwen judgments only, no direct impressions and no mixed targets. It excluded capped section labels. The 47 fitting works span 33 source-defined groups, with 783 failures across 23 groups. The holdout has eight commissioned prompts and five works by a single reserved author. All public-domain authors share the same generic open brief. These are development data with a fixed model split.

On 13 held works the score error was 6.39 points. The global training mean scored 12.75, log length 10.61 and separate source means **5.91**. The student recognized 34.7% of Qwen failures and 98.1% of passes. The very small 0.85-point error on the reserved author contrasts with 9.85 on the commissioned prompts. The average alone overstates what the student learned. Module error on commissioned stories was 19.49 against 16.57 for training module averages.

The [paired comparison](transfer.json) uses 31 earlier human story prompts that stayed outside the fit. The student chose 23 human winners, compared with 21 for the protected utility head and 21 for length. It won five and lost three against length on the prompts where they differed (exact two-sided p=.727). It chose the longer draft on 23 of 31 prompts. On 15 close-length pairs it matched the reader choice on 11 versus eight for length. On the 16 pairs with full Qwen grades, the student and Qwen selected the same draft only eight times. These exposed comparisons support further independent testing.

For the same 60 complete works, full coverage on six CPU threads took 208.2 seconds plus a small cached readout, against 750.2 seconds for the six local GPU rubric requests per work combined. This is a measured 3.6× time ratio across different hardware and outputs. The student returns scores without written evidence. No production, controller, or autonomous reward change follows from this experiment.
