# A held-out speaker-attribution diagnostic

We compared two instructions for identifying the speaker of a quotation in a
literary excerpt: direct attribution with an exact source locator, and the same
locator plus a required separate supporting cue. A simple nearby named-dialogue
tag was a no-model baseline. This is a narrow editorial diagnostic, not a test
of overall literary quality or reader preference.

Eight author-string-separated LitBank excerpts were selected from source
metadata, excluding named works and authors already exposed in this project.
The four development excerpts and their labels were separate. We fixed the
comparison, first-six text-only quote selection, output validation, analysis
and advancement criteria before opening the eight held-out texts or labels.
All 16 Sol 6.1/high responses completed and were frozen before the quotation
and coreference references were read. The two arms saw identical source and
candidate payloads; arm order alternated by excerpt. Both also received the
same retained native operating instructions, so the condition is not an
instruction-free prompt.

On 36 selected candidates that exactly match released annotated quotations:

| Method | Correct | Wrong | Abstained | Unmapped | Correct / 36 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 31 | 0 | 2 | 3 | 86.1% |
| Cue required | 32 | 0 | 2 | 2 | 88.9% |
| Named-tag heuristic | 6 | 6 | 24 | 0 | 16.7% |

The cue condition improved one unmapped direct response; the other 35 outcomes
were unchanged. Its gain of 1/36 (2.8 percentage points) missed the fixed
10-point advancement threshold, so this candidate **failed the screen**.
A descriptive 4,000-draw bootstrap resampling works gives a cue-minus-direct
interval of 0 to 8.1 percentage points; eight works do not establish a broad
performance range. Both model conditions yielded valid responses on all works.
Mapped-only accuracy was 31/31 direct, 32/32 cue, and 6/12 for the heuristic;
unmapped and abstained cases remain in the main denominator.

The text-only detector found 184 candidates before the six-per-work limit.
All 167 released quotation spans matched uncapped candidate spans; the cap
selected only 36 of those 167, leaving 131 unselected. Twelve of the 48 selected
candidates had no exact released annotation match: both model conditions
assigned one and abstained on 11; the heuristic abstained on all 12. These
are not assumed false positives because annotation coverage is uncertain.
The detector does not cover every possible dialogue form.

Source anchors were matched to annotated person coreference clusters, not
independently judged for semantic support. Incorrect or missing annotations,
unlinked mentions and this mapping rule can affect measured results. The small
set is separated using author display strings, not a guarantee of independence
or model-training nonexposure. Excerpts are not complete novels. These results
do not validate a canonical rubric change, human alignment, or general-purpose
speaker attribution.

The source is [LitBank](https://github.com/dbamman/litbank), pinned to commit
`3e50db0ffc033d7ccbb94f4d88f6b99210328ed8`. `aggregate.json` contains only
totals and commitments. `project_aggregate.py` reproduces that projection from
the retained private result; the excerpt, annotation, request and individual
response files remain local. The repository's source license and the paper's
description differ, so this report does not redistribute annotation files.
