# PsychDepth: CWR domains against reader dimensions

On this selected development panel, the CWR **effect** domain ranked stories
more consistently with each of five reader dimensions than CWR's overall
score did. This is a retrospective diagnostic, not an evaluated replacement
for the overall score. These results suggest a focused comparison is worth
prospectively testing; they do not establish that reweighting improves CWR.

The same 51 of 61 planned stories form 110 of 158 planned within-premise
pairs across ten premises. Five repeated readers supply 550 of 790 planned
reader-pair slots per dimension. Agreement credit is 1 for the same direction,
0 for the opposite direction, and 1/2 when either side ties. Credits are
averaged within premise and then equally across premises. Reader directions come
from separate scalar ratings, not direct pairwise votes.

| Reader dimension | CWR overall | Sol PDS component | CWR character | CWR effect | CWR mechanics |
| --- | ---: | ---: | ---: | ---: | ---: |
| Authenticity | 0.5310 | 0.5237 | 0.5573 | 0.5847 | 0.4050 |
| Empathy | 0.5303 | 0.5697 | 0.5550 | 0.5973 | 0.4140 |
| Engagement | 0.5287 | 0.5067 | 0.5543 | 0.6070 | 0.3730 |
| Emotion provoked | 0.5113 | 0.5237 | 0.5540 | 0.5620 | 0.4093 |
| Narrative complexity | 0.5133 | 0.5777 | 0.5457 | 0.5650 | 0.3990 |

The CWR domains reuse verdicts from the full assessment. Each domain's saved
observed points are divided by its nominal points; the domain score omits the
overall score's penalties and may have a different assessed-question mix.
Thus these are not new, independent model judgments or equally constructed
measures. Across the 110 pairs, the overall score ties none, character ties 4,
effect 16 and mechanics 15. Sol PDS component ties range from 55 to 105,
depending on dimension. The [aggregate](aggregate-v2.json) includes all nine
CWR domains and all five reader dimensions, model and reader ties, and focal
intervals; the displayed domains were selected after the data were inspected.

For effect minus overall, 10,000 paired resamples of the ten premises and five
readers give conditional 95% percentile ranges of −0.0557 to +0.1453 for
authenticity, −0.0163 to +0.1570 for empathy, −0.0030 to +0.1583 for
engagement, −0.0427 to +0.1290 for emotion, and −0.0353 to +0.1420 for
narrative complexity. These unadjusted ranges condition on the observed
stories and assume exchangeable premises and readers. They do not correct the
45 overlapping domain-by-dimension comparisons, source selection, missing
cases, shared dependence or presentation uncertainty.

The low mechanics-domain values are consistent with a previously identified
potential text-encoding issue: 19 of these inputs contained C1 controls, and a
small [paired encoding probe](../hbq-psychdepth-paired-encoding-v1/) changed
several mechanics judgments. What the original readers saw remains unknown;
this does not establish that encoding caused these alignment differences.
The PDS and CWR assessments also differ in construct and prompt. No result here
proves causal improvement, human validation, population superiority or a
release decision.

To reproduce the aggregate from the retained private score and reference files,
run `python -B analyze.py --visual-root <retained-visualization-root> --output
<new-output.json>`. The script checks source hashes and reconciles the overall
and PDS rows against the [prior matched analysis](../hbq-psychdepth-author-pds-20261214/).
A separately written float-based local recount reproduced the character,
effect, overall and PDS point credits for all five dimensions; it did not
independently reproduce the bootstrap. No individual text, judgment or reader
rating is published in this report.

## Follow-up on the previously examined Dryad reader set

As a separate post-hoc check, we applied the effect-domain comparison to 30
already-scored Dryad development stories and their previously opened reader
means. The effect domain was selected from the PsychDepth result above; this
is a different source but not an unused prospective confirmation set.

| Reader mean | CWR overall pair credit | CWR effect pair credit | Difference | Conditional 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Well written | 0.6126 | 0.6310 | +0.0184 | −0.0806 to +0.1133 |
| Enjoyed | 0.6322 | 0.6506 | +0.0184 | −0.0760 to +0.1077 |

Each row covers all 435 story pairs, with half credit for a tie on either side.
Effect ties four model pairs and overall ties none; the reader means tie five
pairs for well-written and four for enjoyed. Spearman correlations against
reader means are 0.3419/0.3813 for overall/effect on well-written, and
0.3773/0.4227 on enjoyed. On their respective scales, overall has 30 distinct
scores and one value in the top 10%; effect has 27 distinct scores, two in the bottom 10% (one at the
floor), four in the top 10%, and two of those exactly at the ceiling.

The ranges are 10,000 paired story-bootstrap percentile intervals, conditional
on the released reader means. Shared readers, source selection, cross-prompt
pairs and unknown historical presentation are not captured. Scores come from
a state-only replay of the pinned current scorer with synthetic evidence,
not authenticated original execution. The small point differences and wide
ranges do not establish an improvement or justify changing the rubric.

[Dryad aggregate](dryad-effect-v2.json). With the retained private inputs,
`python -B dryad_effect.py --visual-root <retained-visualization-root>
--output <new-output.json>` reproduces it. A separate recount using the prior
pair-credit helper matched both methods and axes; it did not independently
reproduce the bootstrap. Earlier [Dryad comparisons and controls](../hbq-dryad-sol-dev30-development-20261023/)
provide broader context. No individual story, score or reader rating is
published.
