# Prospective CoheSentia tie-break result

**The primary screen failed.** On 32/32 selected stories, the direct-first/CWR
candidate earned 0.852868 pair credit versus 0.832918 for the direct judge.
The exact gain was 8/401 = 0.0199501, below the predeclared 0.02 minimum,
even though it rounds to 0.0200. The candidate also exceeded the direct-then-
word-count control by 0.007481. This is a developmental result; no rubric
or default has been promoted.

The candidate orders by direct 1–5 coherence first and uses the existing
seven-leaf CWR confidence projection only when the direct scores tie. The
word control breaks direct ties by longer story. Both methods use existing
judgments; the candidate requires two model calls, compared with one for the
direct judge. The word control is not a trained evaluator.

| Holistic human consensus | Credit | Correct / tied / opposite |
|---|---:|---:|
| Direct, then CWR projection | 0.852868 | 342 / 0 / 59 |
| Direct | 0.832918 | 296 / 76 / 29 |
| Direct, then word count | 0.845387 | 339 / 0 / 62 |
| CWR canonical | 0.834165 | 327 / 15 / 59 |
| CWR confidence projection | 0.850374 | 341 / 0 / 60 |
| Word count | 0.430175 | 171 / 3 / 227 |

All use the same 401 strict human-reference pairs; 95 additional pairs had tied
human consensus and were excluded. Of the 76 direct ties, the candidate's
tie-break agreed with the reference in 46 and disagreed in 30. The 95% story-
bootstrap interval for candidate minus direct was [-0.0258, 0.0607]; against
direct-then-words it was [-0.0538, 0.0769]. These conditional intervals resample
stories, not raters, and the pairs share stories and readers.

On the secondary incremental-consensus reference, 346 strict pairs and 150
human ties gave candidate 0.872832, direct 0.812139, direct-then-words
0.826590 and canonical 0.878613. This secondary result does not change the
prespecified holistic screen. For all 32 cases, direct had nine scores at its
ceiling; canonical had three at floor and ten at ceiling. Confidence projection
had no exact endpoints but three near floor and ten near ceiling, using the
outer 10% of each scale. The holistic human consensus had six floor and nine
ceiling values. CWR weighted coverage ranged from 0.8947 to 1.0; direct was
available for all 32.

The original process completed all 64 serial judgments. All 64 saved native
receipts were replayed and the predictions frozen before the selected human
references were decoded; all 32 holistic and incremental references met the
specified local admission. The [aggregate](analysis-v1.json) and
[independent pair recount](independent-recount-v1.json) contain no individual
stories, predictions or reader records. [Analysis](analyze.py) and
[recount](independent_recount_v1.py) can be rerun with the separately retained
private prediction and reference files and exact amendment bytes; those inputs
are not redistributed here. Reproduction also requires the original frozen
plan, source and receipt evidence described in the private worklog.

This is a follow-up on a different split of the same source used in exploratory
selection. Raters may overlap, the candidate was selected after seeing earlier
results, and wider exposure and model-training history are unknown. The source
concerns short-story coherence, not whole-work quality or independent-source
confirmation. Human-reference availability, a narrow margin, model and prompt
conditions, and exact matching do not establish a general improvement. The
released source repository does not supply a verified dataset license. No
individual source material or annotations are published here.
