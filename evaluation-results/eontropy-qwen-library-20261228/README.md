# Library • English fiction decisions

This development supplement follows [Gallery](../eontropy-qwen-gallery-20261228/README.md). It contains Qwen4 imitation targets. The complete research tranche has 192 works. The release includes 147 fully covered fitting works. The 44 reserved works contribute aggregate measurements only. One development story had six unassessable audience-fit decisions. CWR scored it with 98.71% coverage. Its report and seven replies remain outside this release. All four batches use the CWR short-story questions pinned by the release. Check [sources and reuse](SOURCES.md) before working with the data.

## Reading a row

Resolve the work key first in works.jsonl.gz and then in the [original registry](../eontropy-qwen-grading-bank-20261228/README.md). The release adds 72 works and references 75 existing ones. A key hashes UTF-8 brief, null separator and exact text. The 178 positions in graded.jsonl.gz follow the registry's ordered prose.short_story criteria. Y and N record judgments. X indicates inapplicability and U indicates uncertainty. Use the mask to exclude unresolved positions. The additional uncapped section mask excludes questions whose section evidence reached its character limit. Evidence appears at section level. The local model can cite an unrelated detail or miss an error. Confidence fields are outputs of the protocol and have no human calibration guarantee.

The observed CWR result uses the scoring engine, including its masks, gates and deductions. The direct field contains a separate holistic read. The fast reader studies the observed score. No numeric overall target comes from a reader preference, module average or direct impression. Each record in answers.jsonl.gz keeps the raw model answer for a single slot with hashes and timing. Run `python3 verify.py` beside the other supplements to verify the joins and replay the structured answer fields.

## Independent checks

Stats report archival machine reviews separately for complete stories from one author and for two versions of an Atlas story. The first letter in a two-letter cell is the unanimous reviewer sign and the second is Qwen's verdict. Disputes or missing consensus remain unresolved. Each comparison uses the original vote direction after accounting for presentation order. Separate HANNA rows compare the sum of three human ratings on one dimension only. Benchmark ratings are machine judgments. The longer-work baseline ignores the text. Multiple alternatives can share a prompt. Count distinct groups before interpreting a margin.

The held subset reserves a complete benchmark prompt with four generators, an Atlas writing run and seven HANNA groups from this fit. These are new Qwen decisions. Earlier readers had access to some of the writing and annotations, so these checks cannot establish independent human-level performance. No trained weights are included.

## Results

All 192 works received seven replies each. The 191 fully covered reports include the 44 reserved works. On the one partially covered story, the six unknown decisions were masked for training. Its engine score and available decisions entered both runs. The alignment tables omit that story and comparisons involving it. The four successful windows took 2,448 seconds of worker time, including startup. One separate launch stopped before inference due to host memory pressure.

The CPU experiment used a frozen UltraBERT ensemble and trained 39,751 head parameters for 120 updates. Both arms used 259 works including 111 prior records. Both supervised individual criteria, applicability, the engine score, module profiles and separate archival review, preference and trait channels. Ranked added 109 within-group comparisons on the observed-score head. The 44 reserved works span 15 groups and produce 25 comparisons, six with tied Qwen scores. The writer baseline falls back to source means for unseen writers.

| Method | Observed score MAE | Criterion Brier | Correct on 19 decisions | Correct on 9 close-length decisions |
| --- | ---: | ---: | ---: | ---: |
| Earlier Gallery mixed | 37.17 | 0.299 | 11 | 5 |
| Single | 11.38 | 0.106 | 13 | 5 |
| Ranked | 13.60 | 0.104 | 13 | 5 |
| Source mean | 4.78 | — | 19 abstentions | 9 abstentions |
| Prefer longer | — | — | 8 | 4 |

The source mean's low error indicates a strong source effect. It cannot choose between two works from the same source. Single and Ranked each chose eight of eleven shorter Qwen winners. Single's mean absolute error was 19.09 on texts of at least 1,000 words and 7.79 below that threshold. Both runs agreed with five of five unanimous Atlas editorial preferences from a single writing run. For HANNA engagement, Single agreed with three of seven decisive reader comparisons, Qwen's observed score agreed with two and length alone agreed with all seven. Three additional comparisons had tied ratings. The reader and imitation objectives remain distinct.

On Atlas held stories, archived model reviewers agreed on 21 negative decisions. Qwen marked all 21 positive. In the same-author development set it recovered 28 of 91 agreed negatives. These observations limit the use of the Qwen labels for judging weaknesses. The experimental models remain offline. The [aggregate comparison](comparison.json) includes coverage, sign counts, learning curves and previous-panel regression checks. Pair loss averages the absolute reference gap on mistakes, counting half a gap for abstention. Observed-score gaps are on the unit scale.
