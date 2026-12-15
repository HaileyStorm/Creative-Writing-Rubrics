# PsychDepth: matched historical author-evaluator comparison

On the same selected 51 stories, two author-published historical PDS evaluators
had higher point-estimate agreement with the existing readers than CWR. The
conditional uncertainty ranges include zero, and the evaluators differ in model,
prompting and number of judgments. This is an exposed development comparison,
not evidence of a general winner.

The panel uses 51 of 61 planned stories, ten shared premises and the same five
undergraduate readers. Of 158 planned within-premise story pairs, 110 pairs and
550 of 790 planned reader-pair slots have the compared predictions. Each reader's
reference is the mean of five PDS dimension ratings. A method earns 1 for an
ordering that agrees with that reader, 0 for disagreement, and 1/2 for a model
or reader tie. Credits are averaged within premise, then across the ten premises
with equal weight. These are comparisons derived from scalar ratings, not direct
human pairwise votes.

| Method | Equal-premise credit | Pooled Spearman with reader mean | Ties among 110 pairs |
| --- | ---: | ---: | ---: |
| CWR, current Sol/high saved results | 0.5457 | 0.0810 | 0 |
| Adapted single-response PDS, current Sol/high | 0.6030 | 0.5025 | 31 |
| Author-published GPT-4, three personas | 0.6307 | 0.5435 | 1 |
| Author-published GPT-3.5, three personas | 0.6300 | 0.4339 | 6 |

The last two rows average all five source PDS dimensions across three saved
persona responses per story. Equal weighting is this analysis's choice; it is
not necessarily the authors' published aggregation. Their files are historical
source-provided outputs, not new calls or evidence of current model access.
Matching checks story ID, source author-model label and strategy, and all three
persona IDs. The files do not bind the exact text presented to those evaluators
or to readers. Their prompts, model, number of responses and historical context
are not matched to the Sol conditions, so the contrast does not isolate a rubric
or model effect.

On their respective scales, none of the 51 CWR, GPT-4 or GPT-3.5 composite
scores falls in the outer 10%; four adapted-PDS scores fall in the bottom 10%,
and none reaches the top 10%. None of the four methods reaches an exact scale
endpoint. These counts use 0–100 for CWR and 1–5 for the PDS composites; near
floor and ceiling mean at or within 10% of the respective scale range. Distinct
score counts are 51, 6, 29 and 26 in table order.

A post-hoc paired bootstrap resampling the ten observed premises and five
observed readers together for 20,000 draws gives GPT-4-minus-CWR a 2.5th–97.5th
percentile range of −0.0593 to +0.2187; GPT-3.5-minus-CWR is −0.0407 to +0.2017.
The intervals assume those observed units are exchangeable, condition on the
selected stories and available predictions, and do not address the missing
cases, shared dependencies, historical presentation or reader sampling. They
are not a population confidence guarantee. The 51-story [previous comparison](../hbq-psychdepth-reader-comparison-v1/)
also reports the related adapted-PDS and word-count controls and their limits.

The source dataset and judgments were previously examined. Nineteen of these 51
CWR inputs contained C1 controls; the [encoding investigation](../psychdepth-c1-score-association-v1/)
does not establish what readers or historical evaluators saw. Source rights,
individual outputs and any inference about backend identity are separate from
this aggregate. No stories, individual scores, reader ratings or prompts are
published here.

## Persona variation in the composite

The author files contain three differently instructed personas per historical
model and story. On the same 51 stories, five-reader composite and 110 pairs,
the following post-hoc comparison uses each persona's five-dimension mean and
compares it with the mean of all three personas' scores. The average single
credit weights each of the three personas equally; it is not a single call.

| Historical model | Single-persona credit range | Average single credit | Three-persona mean credit | Single-persona tied pairs | Mean-score tied pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-4 | 0.6000–0.6393 | 0.6142 | 0.6307 | 6–19 | 1 |
| GPT-3.5 | 0.5763–0.5970 | 0.5881 | 0.6300 | 14–27 | 6 |

For each model, at least two personas gave opposite strict orders on 42 of 110
pairs. These need not be the same 42 pairs between models. GPT-4 personas all
strictly agreed on 50 pairs; GPT-3.5 personas did so on 41. Remaining pairs
include ties. The mean score reduces ties, but on this panel it did not exceed
the strongest single GPT-4 persona's credit.

A paired, post-hoc premise-and-reader bootstrap of mean-score credit minus the
average individual-persona credit gives a conditional 95% percentile range of
−0.0276 to +0.0569 for GPT-4 and −0.0006 to +0.0936 for GPT-3.5. These ranges
condition on the selected cases, readers and the three fixed personas; they do
not resample personas, resolve missing cases or establish population effects.
The personas are different instructions, not repeated calls under one prompt,
so this is instruction sensitivity rather than a same-prompt repeatability
estimate. Averaging uses three outputs instead of one and cannot be interpreted
as an equal-cost improvement. All findings use previously examined development
references and the original source has no exact model-input/display binding.

[Aggregate](composite-personas-v1.json). With the same retained private inputs,
`python -B composite_personas.py --visual-root <retained-visualization-root>
--author-source-root <author-csv-directory>` reproduces the comparison; it
requires the retained `aggregate-v1.json` in that directory. A separate local
recount using component sums reproduced the credits, ties and pair-order counts.
## Per-dimension diagnostic

As a post-hoc diagnostic, each method was compared with each reader's rating
on the corresponding PDS dimension, on the same 110 pairs and 550 reader-pair
slots. Entries show equal-premise credit, with the number of model-tied pairs in
parentheses. CWR is its **overall** score repeated against each reference; the
PDS methods use the corresponding component. The constructs therefore differ.

| Reader dimension | CWR | Sol PDS adaptation | Author GPT-4 | Author GPT-3.5 | Reader-tied slots |
| --- | ---: | ---: | ---: | ---: | ---: |
| Authenticity | 0.5310 (0) | 0.5237 (92) | 0.5587 (19) | 0.5453 (30) | 139 |
| Empathy | 0.5303 (0) | 0.5697 (80) | 0.5370 (17) | 0.5733 (27) | 128 |
| Engagement | 0.5287 (0) | 0.5067 (105) | 0.6167 (19) | 0.5773 (23) | 101 |
| Emotion provoked | 0.5113 (0) | 0.5237 (82) | 0.6050 (15) | 0.6133 (23) | 123 |
| Narrative complexity | 0.5133 (0) | 0.5777 (55) | 0.6287 (5) | 0.6177 (12) | 121 |

The single-response Sol adaptation assigned 50 of 51 stories engagement 2/5
and one story 1/5, accounting for its 105 tied pairs. CWR produced no ties on
these pairs but still had modest reader agreement; resolution alone is not
accuracy. Historical author GPT-4's three-persona **mean** tied 19 engagement
pairs, while its individual personas tied 41–57 each. The mean scored 0.6167,
compared with 0.5707–0.5860 for the individual personas. Across all five
dimensions and both historical models, their three-persona mean tied fewer
pairs than each contributing persona. This is a descriptive calculation on the
same saved outputs, not a new controlled evaluation of averaging or evidence
that more calls will improve another task.

The dimension comparisons were chosen after seeing the panel. The
[aggregate](dimensions-v1.json) supplies conditional paired premise-and-reader
bootstrap intervals for each contrast; they are unadjusted for multiple
comparisons, assume exchangeability of the observed units, and do not cover
missing cases, source encoding or the choice of analysis. They should not be
read as independent confirmations. The [persona aggregate](persona-resolution-v1.json)
contains the matching single-persona ranges. The broad CWR score, specific PDS
components, model settings, prompts and number of calls differ, so these
results cannot identify a causal rubric or model effect.

With the same private inputs, `python -B dimensions.py --visual-root
<retained-visualization-root> --author-source-root <author-csv-directory>`
reproduces the dimension aggregate. After placing the pinned `dimensions-v1.json`
in that author-source directory, the same arguments to `persona_resolution.py`
reproduce the persona aggregate. Both emit aggregates only.
## Reproduction

[aggregate.json](aggregate.json) contains only aggregate counts, summaries and
source commitments. With the retained private CWR study and the author files,
run:

```text
python -B analyze.py --visual-root <retained-visualization-root> --author-source-root <author-csv-directory>
```

The script checks the existing input and source hashes, compares the same
51 cases, and prints aggregates; an optional `--output` creates a new file.
The author CSVs are [GPT-4](https://github.com/PlusLabNLP/psychdepth/blob/dcdbb4fa2ae63fc347cd0164c9603dd2461380fa/human_study/data/processed/gpt-4_annotations.csv)
and [GPT-3.5](https://github.com/PlusLabNLP/psychdepth/blob/dcdbb4fa2ae63fc347cd0164c9603dd2461380fa/human_study/data/processed/gpt-3.5_annotations.csv).
The inputs needed to reconstruct the CWR/reader joins remain local. An independent
local direct-CSV recount matched the four exact credits and tie counts; neither
calculation authenticates the historical author calls or reader display.

A [post-hoc CWR domain comparison](../hbq-psychdepth-domain-dimensions-20261215/) also examines the same five reader dimensions and reports the complete domain matrix and its limitations.
