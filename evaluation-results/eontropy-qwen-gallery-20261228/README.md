# Gallery • complete English stories and revisions

This research supplement follows [the first decision bank](../eontropy-qwen-grading-bank-20261228/README.md) and [the second fiction batch](../eontropy-qwen-fiction-20261228/README.md). Both new grading runs used [CWR 1.4.22 at this revision](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/cb11e9b319cdd7d3304fbf39b895ac7821d8c0f2). The 116 application file digests matched upstream. Local Stock Qwen4-35B-A3B NVFP4 used constrained evidence-first packets with thinking off. It supplied weak imitation targets. No new human evaluations were commissioned.

## How to read the evidence

**Human creativity assessments.** Salesforce's Art or Artifice archive supplied three binary expert judgments on each of 14 creativity tests for 24 AI-written versions of eight plots. The source join checked both the exact plot and submission and reproduced the published majority. The 1,008 votes contain 209 positive and 799 negative responses. The order of total votes is a descriptive measure of creativity-test success. It is neither a CWR grade nor a direct side-by-side preference.

Within plots the observed CWR scores gave the same order as expert counts in 20 of 24 comparisons. A baseline that ignored both texts and ranked the three generators by mean expert counts on the other seven plots also got 20. Choosing the shorter draft got 18. Qwen got every comparison right in five plots, the generator baseline in four, and length in two. This panel alone cannot separate literary discrimination from generator effects. The direct Qwen impression matched 12 of 23 decisions with one tie.

**Independent machine reviews.** On these same 24 works, 643 of 912 archived Sol High and Grok decisions had a shared sign on identical question payloads. Qwen supplied a sign on 626 of those. It matched 278 of 326 shared failures and 140 of 300 shared passes. Retain missing references, disagreement and inapplicability separately. Comparisons between related expert creativity tests and CWR questions in the specific field are diagnostics, without an assumed equivalence of standards.

**Matched edits.** Twenty-four complete English stories have an original and one local revision. The short passage replacement varies by work. The pair shares the same author and brief, and the longer draft is under 1.105 times the shorter by word count. Two earlier blinded model readers, Sol Medium and Astra Medium, saw a shared narrative with alternatives at the changed span, in opposite orders. They assessed 40 exact question wordings, holistic editorial impressions and preference separately. Fifteen pairs had the same decisive choice, six had opposing choices and three had a tie from one reader. These are correlated judgments. No training label assumes the original or the revision wins.

**Targeted verification.** For the first twelve pairs by minimum length we restricted escalation to development authors, previous hard questions, opposite local signs and criteria outside the earlier 40. Sol High reviewed four cells in two independent blind packets. It failed spelling in both versions of one story and reversed the local direction for repeated scene beats in the other. A single Astra High check of that reversal passed both versions. Neither referee settles the literary preference. All six responses passed the citation rules, with eleven verified spans. Only the Sol observations enter the diagnostic mixed replay. No whole-rubric teacher calls were made.

## The data

* [Works](works.jsonl.gz) adds the original and revised texts for 17 development pairs. [Grades](graded.jsonl.gz) joins those 34 works and 30 other released works to their source, family, application revision and underlying model records. Use the first bank's [work registry](../eontropy-qwen-grading-bank-20261228/works.jsonl.gz) and [ordered criteria](../eontropy-qwen-grading-bank-20261228/criteria.json). Keys hash the exact UTF-8 brief, one NUL byte and the text.
* [Responses](answers.jsonl.gz) carries all seven returned messages per released work. Y and N are pass and fail. X is inapplicable, U is unassessable. Use the uncapped section mask to exclude truncated evidence. A section observation covers multiple questions and is not an independently verified quotation. The separate direct score is a diagnostic only. Overall refers to the actual score reported by the strict scorer for the supplied judgments.
* [Independent records](independent.json) and [matched indices](contrast.json) link exact brief, work, criterion and session hashes. Indexing begins at zero. Votes share works and are not interchangeable with Qwen outcomes. Keep all earlier archived judgments in their original sources.
* [Statistics](stats.json), [revision stability](revision-stability.json) and [decision results](student.json) include aggregate-only results for the 32-work evaluation fold. No new split confers permission to move an older reserved item into training. [Sources and rights](SOURCES.md) contains the edition pins. Run `python3 verify.py` in this directory within a full checkout to verify the releases, coverage and section outputs.

In the alignment tables, the first letter is the shared reference sign and the second is the local answer. Shared sign recalls exclude masked local responses. The Brier diagnostics start from .90 for a local pass and .10 for failure. Add four such pseudo-observations to the fitting-fold counts for the same local sign or the same sign and question. Compare with the constant fitting mean and all-pass control. No diagnostic probability replaces an observation. The transfer check uses the other source's fit fold, whose sign prevalence and reviewer mix differ.

## Decision experiment

The earlier head matched Qwen's order on 8 of 16 exposed WPB human comparisons with full grades. In seven of the eight mismatches it selected the longer work. No penalty deduction changed the direction. The head agreed with readers on five of the eight mismatches. Separate the cost of imitating a particular model from the cost of missing the editorial choice.

The two new readouts use identical full-coverage frozen UltraBERT representations, training order, starts and 80 updates. Both fit original Qwen decisions, applicability, applicable modules and a separate reported overall score. Mixed adds within-group score differences, consensus criterion evidence, a 14-output expert creativity task and an auxiliary editor preference channel. The control computes those same losses at zero weight. All human WPB comparisons remain outside updates. No direct impressions, new targeted Sol decisions, Astra checks or substituted scores enter the fit.

The split includes 111 fitting works in 63 groups. The new evaluation fold covers six commissioned prompts, twelve versions from four plots and fourteen variants from three reserved development authors. Neither generator identity nor length is supplied to the readout. Original pretrained or previously adapted readers may have encountered these literary sources. This is a development comparison and no checkpoint was chosen on the held results.

## Results and limitations

The two runs completed 96 full readings of 133,043 words. Of these, 69 have at least 1,000 words and the longest has 6,089. None measures novel-scale understanding. There were 12,438 passes, 3,527 failures and 1,123 inapplicable answers. The 93 capped direct explanations stayed outside updates.

| Collection | Texts | Pass | Fail | Out of scope | Mean reported score |
|---|---:|---:|---:|---:|---:|
| Expert-rated versions | 24 | 1,678 | 2,270 | 324 | 29.96 |
| Commissioned fiction | 24 | 3,094 | 970 | 208 | 68.69 |
| Original and revised stories | 48 | 7,666 | 287 | 591 | 95.52 |

On the 15 edits with two decisive, agreeing earlier reviewers, Qwen matched five, opposed seven and tied three. Choosing the original matched four. Choosing the longer version matched eight. Across the 40 overlapping questions per pair, both earlier reviewers agreed on a shared sign for each version and Qwen gave two signs in 820 cases. The independent sign stayed the same in every such case, while Qwen changed 31. The data can test stability but cannot estimate sensitivity to agreed sign reversals.

On the 333 signed held TTCW observations, adjusting by local sign and criterion improved Brier error from .296 to .141. A control using only training prevalence for that criterion, shrunk toward training-source prevalence by four pseudo-observations, reached .128 without any Qwen prediction. On 519 Bindery observations the corresponding results were .038, .015 and .006. Only eight Bindery references failed. Applying the TTCW correction there worsened error to .052. Source differences dominate this comparison.

| Fixed readout | Score MAE on 32 new texts | Module MAE | Signed Brier | Failure recall | Human WPB choices | Same WPB order as Qwen |
|---|---:|---:|---:|---:|---:|---:|
| Earlier student | 18.60 | 16.42 | .172 | 37.4% | 23/31 | 8/16 |
| Expanded Qwen only | 9.41 | 15.96 | .103 | 63.4% | 21/31 | 8/16 |
| Mixed | 10.23 | 15.69 | .100 | 64.9% | 22/31 | 8/16 |

A constant estimated separately for each source from its fitting works achieved 8.52 points MAE. On the 26 new works of at least 1,000 words, the expanded Qwen-only estimate improved from 22.56 to 11.17. On six shorter works it worsened from 1.42 to 1.82. On the earlier 13 works its error rose from 6.39 to 7.34. The mixed model chose the longer WPB version 26 times and matched only three of ten shorter winners. Keep the earlier preference route.

The auxiliary expert head ordered the creativity counts correctly on all twelve comparisons in four plots held out of these updates. **All 24 TTCW texts belonged to the earlier frozen reader's expert-training partition.** This is an exposed transfer diagnostic. Even a generator-only predictor got ten of those twelve. The mixed editorial utility ordered three of five new held edits where both earlier editors agreed, too few for a reliable claim.

Compute used 672 local requests, 2,141,003 input tokens and 299,531 generated tokens. Qwen request time was 1,198.55 seconds. The frozen CPU passes on these 96 texts took 138.22 seconds on six threads, compared with 1,161.11 seconds for local GPU rubric requests on the same texts. Written evidence and official scoring are only available on the latter path. Fitting the 39,457-parameter decision readout on cached representations took about one second per arm. The first service stopped after 128 requests. All 128 completed responses matched the engine count. A separate lease completed the remaining 208. No packet was repeated.
