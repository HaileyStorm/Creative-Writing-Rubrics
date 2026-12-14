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
