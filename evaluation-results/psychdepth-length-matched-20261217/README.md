# PsychDepth: similarly sized stories

On the previously opened 51-story, five-reader PsychDepth development panel,
historical author-published psychological-depth judgments aligned better with
reader ratings than CWR. This post-hoc sensitivity asks whether that pattern
persists among stories from the same premise with similar word counts. It uses
existing predictions and references; no new judgments or human ratings were
collected. The 10% primary window and 20% sensitivity were recorded before
examining these restricted outcomes, but the wider panel was already exposed.

Pairs qualify when the absolute word-count difference divided by the longer
story's count is at most the indicated cutoff. Words are casefolded Unicode
`\w+` tokens, matching the earlier lexical analysis. Credit is 1 for matching
the reader direction, 0 for opposing it and 0.5 when either side ties. First
average pair-reader credit within each represented premise, then average the
premises equally. The 20% set includes the 10% set.

| Method | <=10%: 33 pairs, 9 premises | <=20%: 51 pairs, 10 premises |
| --- | ---: | ---: |
| CWR | .5194 | .5811 |
| Current adapted PDS | .6574 | .5547 |
| Historical author GPT-4 PDS | .6902 | .6656 |
| Historical author GPT-3.5 PDS | .6556 | .6494 |
| Word count | .4535 | .5456 |

The windows cover 34 and 40 stories respectively, with 165 and 255 reader-pair
slots, including five and 11 reader ties. Model tied-pair counts in table
order are 0/9/1/4/0 and 0/15/1/4/0. Detailed pooled slot partitions appear in
`aggregate.json`; pooled counts should not be mistaken for equal-premise
credit. Other incomplete stories and pairs remain outside these selected sets.

Leaving out each premise in turn gives GPT-4 PDS minus CWR ranges of
[+.0671, +.2421] and [+.0494, +.1383]; current adapted PDS minus CWR ranges
are [+.0302, +.1906] and [-.0654, +.0818]. These are sensitivity ranges,
not confidence intervals. The historical specialist signal persists in both
windows, while the current adapted specialist does not at the wider cutoff.
This motivates investigating depth-specific criteria; it does not identify
the cause or prove a general advantage.

Stories, premises and the five readers recur across comparisons, and subsets
are nested. The historical author outputs used different models and prompts;
their exact model-visible texts and provider execution are not authenticated
here. The current methods also use different prompts. Length matching does
not eliminate other differences, establish causation, or provide independent
confirmation. No scores or rubric defaults are changed.

`analyze.py` reconstructs the aggregate with exact arithmetic from pinned,
private earlier data and the existing selective reference projector. Run
`python analyze.py PRIVATE_VISUALIZATION_ROOT`; the required source data are
not distributed here. The script emits aggregates only. An independent
recount reproduced the original 110-pair comparison before these subsets and
matched the results here.
