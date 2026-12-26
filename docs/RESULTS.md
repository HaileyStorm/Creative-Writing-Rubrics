# Results and evidence

This page is the short public map of what HBQ-RS has established, falsified,
and left open. Results are scoped to their named artifacts, rubric version,
prompt, batch geometry, and evidence boundary. `Positive` means a declared
product test succeeded; `Negative` means a proposed claim or treatment failed;
`Bounded` means the result is useful but does not support a broader promotion.

## Recent reader and revision development evidence

**Novel excerpts.** On [12 selected NarraDetect passages](../evaluation-results/hbq-narradetect-novel-pilot-v1/README.md#how-much-can-abstentions-change-the-result),
the direct event rating outscored the CWR causality question by at least
.071 across all 21 strict coder comparisons under every tested assignment
of missing scores. Collapsing the direct scale to two levels or omitting
one coder can reduce that minimum to zero. For world building the result
can reverse. These are bounds on the selected observations, not estimates
of whole-novel quality. [One coder supplied all six event preferences](../evaluation-results/hbq-narradetect-novel-pilot-v1/README.md#which-preferences-did-another-coder-support)
scored by both methods. On four other pairs with two coders in agreement,
direct matched all four and CWR was unavailable.
On the 18 comparisons with usable direct event ratings, even [optimally
filling the missing CWR answers](../evaluation-results/hbq-narradetect-novel-pilot-v1/README.md#is-a-binary-answer-the-limiting-factor)
could reach only .778 versus .972 for direct. Matching that score with a
binary rule would also require changing at least three assessed answers.

**Repeated imagery rankings.** [Breaking vividness ties by length](../evaluation-results/hbq-graded-imagery-41-20261223/README.md#does-the-length-tie-break-repeat)
added 97 net correct repeated orders across 779 reader-mean pairs.
Applying word count twice on pairs tied by both readings accounted for
87 of those 97. The rule also introduced 20 reversals. The remaining
gain was uncertain, and two earlier panels gave mixed results.

**Psychological depth.** [Matching premise, strategy and length](../evaluation-results/psychdepth-strategy-20261223/README.md#matching-strategy-and-length-together)
left 12 pairs within 10% in length and 22 within 20%. A focused score
earned .725 and .635 versus .538 and .500 for full CWR. Both paired
ranges for the difference included zero. These small, overlapping
subsets lack matched repeat grades.

**Visual anchors.** In [eight Oz chapters](../evaluation-results/vdl-visual-anchor-v1/README.md),
the word with the highest visual rating located a marked description
with .719 hit credit, compared with .668 for general sensory strength
and .542 for random selection. The paired advantage over general strength
was +.0512 [.0010, .1003]. The [1.4.10 lookup](visual-anchor.md)
reproduced all 916 frozen selections. This test covered sentences with
both marked and unmarked words. It did not measure literary quality.
In an [unfiltered follow-up](../evaluation-results/vdl-visual-anchor-v1/README.md#unfiltered-use)
on the same chapters, the lookup suggested a word on 897 of 916 lines.
Credit for landing inside **both** annotators' descriptions was .356,
versus .341 for sensory strength (difference +.016 [−.010, .039]).
Use it to inspect a description already identified by a reader.

**Transfer failed for pictured objects.** In [4,913 Flickr30k captions](../evaluation-results/flickr-visual-anchor-v1/README.md),
the visual word landed in a phrase linked to a human bounding box less
often than the strongest general sensory word (.825 vs .869; difference
−.044 [−.057, −.031]). This changes the source and the target together.
It does not establish which method works better in another novel.

**Revision decisions.** Among [eight AI drafts](../evaluation-results/hbq-revision-triage-v1/README.md),
three of six unanimous winners between edits failed to improve the
original consistently. The [revision helper](benchmarking.md#did-the-preferred-revision-improve-the-draft)
reports those outcomes separately. Screening advice before editing
retained six consistent gains but missed eleven. Do not treat a negative
review as an automatic veto.

**Metaphor context.** On [22 Italian expressions](../evaluation-results/literary-metaphor-context-v1/README.md),
three of four checks never varied. The checklist consistently ranked
only three reader-rated gains correctly and sixteen incorrectly across
227 strict pairs. It never reversed a ranking, but tied twice on 172
of the 231 pairs including reader ties.

In [one six-chapter revision](../evaluation-results/hbq-chapter-sampling-v1/README.md),
the rewrite gained 7.89 points globally but lost 2.22 on the chapter
mean. Selecting three chapters independently in each draft reversed
the chapter comparison in 69 of 400 combinations versus none of 20
matched selections. These are recombinations of fixed judgments. The
1.4.9 HTML scorecard shows how many eligible units a sample covers.
Using just the first two chapters, a loss of 0.40 points per remaining
chapter would have erased the rewrite's lead. The [omission analysis](../evaluation-results/hbq-chapter-sampling-v1/README.md#what-could-an-editor-tell-before-grading-the-rest)
distinguishes this threshold from uncertainty in observed scores.

Against [51 individual readers](../evaluation-results/hbq-graded-imagery-41-20261223/README.md#how-well-do-repeated-judgments-match-individual-readers)
on 40 poems, direct vividness earned .574 and .581 on two readings;
graded imagery earned .568 and .569. Other readers earned .6535 when
predicting each reader's ordering. CWR's six questions never reversed
an order, but tied twice on 22,004 of 26,014 strict reader comparisons.
The [repeat index](../evaluation-results/competitor-interim-20261214/repeat-index.csv)
now includes 95 rows. Of those, 69 report the share of strict reader
comparisons ranked correctly twice minus the share wrong twice. Breaking
graded imagery ties with word count added 100 net correct orders on
779 pairs, but 62 came from replaying length on double ties. The remaining
gain was uncertain (+.049 [−.017, .123]). Compare
methods within the same study and scope. On the [24 poems with both
questions citing evidence](../evaluation-results/hbq-graded-imagery-41-20261223/README.md#does-broader-evidence-predict-stronger-imagery),
all 48 CWR scores were at the ceiling. Zero drift here meant no
discrimination across any of the 275 strict reader pairs.

The 1.4.8 source distribution includes the [second-source imagery test](../evaluation-results/hbq-chaudhuri-poetry-vividness-20261215/README.md#does-the-imagery-advantage-on-conflicting-rankings-transfer).
On 84 poem pairs where reader imagery and appeal rankings opposed each
other, confidence scored .679 versus .762 for direct vividness. It
also trailed on the 213 agreeing pairs. Neither the confidence rule
nor the experimental imagery prompts replace the canonical score.

In [48 blind comparisons of existing revisions](../evaluation-results/hbq-revision-triples-v1/README.md),
the eight clean drafts split 3–3 between CWR and strong generic feedback
with two mixed outcomes. Only two CWR edits and three generic edits
consistently improved over the original without voice loss or a new
defect. Four excerpts with an execution exception are reported separately.
These are model judgments, not human preferences.

On [24 synthetic poems](../evaluation-results/hbq-imagery-detail-cross-v1/README.md),
varying both sensory detail and the ending exposed a limit of the
two-rating probe. Clarity separated every plain and detailed version
but used just two values. Four of six objects met the joint repeat
rule; the clock and pear tree did not. Some swapped endings also made
sense. No reader or revision advantage follows.

After 1.4.6 the [repeat index](../evaluation-results/competitor-interim-20261214/README.md)
grew to 65 rows. On [four new synthetic image lines](../evaluation-results/hbq-imagery-bridge-v1/README.md),
asking how a particular detail supported an inference kept the intended
order on both readings for three lines versus two with a removal prompt.
Vividness was always at ceiling. The gain was on a literal question,
not the metaphor block. No reader alignment follows.

On [five later HANNA stories](../evaluation-results/hbq-multisample-human-direction-v1/README.md#does-the-psychdepth-score-transfer),
both focused depth rules scored zero on 20 of 25 readings and kept 40
strict orders, all opposed to the human aggregate. On [41 poems](../evaluation-results/hbq-graded-imagery-41-20261223/README.md#second-reading),
graded imagery improved first-pass reader agreement over six CWR questions
but retained fewer strict rankings than direct vividness (359 vs 566 of
820). Its repeat credit was .640 versus .661 for direct. No promotion.

The [evidence behind those scores](../evaluation-results/hbq-graded-imagery-41-20261223/README.md#do-the-two-imagery-questions-find-different-evidence)
was more repeatable than the grades suggest. Six of nine grade changes
cited identical text. On 24 poems with matched CWR quotes, overlap was
.907 for the same question across readings versus .516 when swapped.
Preserve the diagnostic distinction; its scoring value remains unproven.

**Imagery calibration correction (affects 1.4.0–1.4.3 source archives):**
the original scoring-step bootstrap
compared absolute scores instead of absolute errors. Use
`hbq-poetry-confidence-scoring-step-20261221/aggregate-v2.json` under
`evaluation-results/`. Confidence minus direct MAE has corrected 95%
intervals [.0665, .1481] and [.0548, .1739] on the 27- and 28-poem panels.
Against the midpoint, the first interval includes zero. Point estimates
and ordering results are unchanged.

The 1.4.6 source archive includes that correction. It also includes a 47-row
`repeat-index.csv` and its standard-library generator `repeat_index.py`
under `evaluation-results/competitor-interim-20261214/`. Four
results explain why repeatability and discrimination are reported together:

- On ten LAMP pairs, the R391 profile preserved nine Grok rankings,
  four of them wrong twice against the professional majority. It kept
  fewer correct Sol rankings than the historical baseline (four vs five).
- On 25 Chaudhuri poems, even the best retrospective ordering of six
  verdict patterns reached only .604 reader agreement versus .743 for
  direct vividness. On a separate five-poem synthetic repeat, confidence
  broke persistent ties but reversed four of ten pair rankings.
- On 110 PsychDepth pairs, pooling 12 focused questions reached .608
  agreement versus .546 for full CWR. The paired difference interval
  included zero. On three separate stories, both rules preserved all
  ranks, but one changed verdict moved the pooled score by 9.09 points.
- On the clean revision story and poem, all 12 fixed-order choices
  repeated. Swapping positions changed six winners. Every switch favored
  the first slot. These are model judgments, not human revision outcomes.

In the separate two-novella pilot, a holistic judge rated 10 of 12
matched map or summary inputs where every dependency question went
unassessed. All 12 matched leaf repeats on those restricted inputs were
repeated abstentions. See `evaluation-results/hbq-longform-representation-supplement-v1/`
in the source archive for missingness and admission-policy sensitivity.

The [imagery highlights](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/7df8079a6cad7e26b6b4540752278a7a84f23443/evaluation-results/hbq-poetry-image-components-20261223/README.md) selected by two rubric questions did not improve a sensory-word baseline on any of four reader panels (88 of 90 poems usable). All four paired intervals included zero. On [PsychDepth](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/7df8079a6cad7e26b6b4540752278a7a84f23443/evaluation-results/psychdepth-strategy-20261223/README.md), a vote across nine domains improved agreement by .026 only because it declared ties. The 11 actual order reversals slightly reduced agreement.

In [five stories with recurring criticisms](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/7df8079a6cad7e26b6b4540752278a7a84f23443/evaluation-results/hbq-cohesentia-repeatability-20261215/README.md), all 13 repeated NOs pointed to overlapping text, but only six repeated the same full set of located passages. [Disputed flags](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/7df8079a6cad7e26b6b4540752278a7a84f23443/evaluation-results/hbq-review-flag-repeatability-20261223/README.md) can recur too. Inspect the cited passages before revising.

The [two-novella comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/7df8079a6cad7e26b6b4540752278a7a84f23443/evaluation-results/hbq-longform-representation-supplement-v1/README.md) depends heavily on how quotes with changed line endings are admitted. Strict matching retained one full-text diagnostic case-cycle and no full-text holistic pairs. This limits claims about what shorter representations lose.

The [perceptual-strength baseline](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-poetry-perceptual-strength-20261223/README.md) passed its development screen in two additional reader groups on ten Porter–Machery poems. It scored .591 and .556, ahead of direct vividness and the six-question CWR score, but tied word count in the second group. It lost to direct vividness on Chaudhuri and the first on006648 panel. This supports including a lexical comparator, not a new default.

The [MFA confirmation eligibility check](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-mfa-confirmation-plan-v1/README.md) found six proposed confirmation targets already used for development. Excluding them brings the fine-tuned development count to at least 16, above the original limit of 12. The 20/30 design is infeasible, and none of the remaining targets is certified unused.

The [interim matched competitor table](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/competitor-interim-20261214/README.md) brings together the available expert, reader, specialist, direct-judge and simple-control comparisons. It remains a selected and incomplete evidence map: cohorts, target constructs, scales and missingness differ, so its rows are not a pooled leaderboard. The [selected cross-dataset evidence matrix](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-cross-dataset-evidence-matrix-v1/README.md) is a companion source-hashed view of matched panels and mechanism studies; it keeps the same population and overlap limits.

In the [prospective CoheSentia coherence comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-cohesentia-coherence-20261215/README.md), all 49 planned stories were scored before their labels were opened. On 815 strict-reference pairs, the seven-criterion canonical score, its confidence projection, a direct coherence judge and word count earned 0.853, 0.902, 0.914 and 0.579 credit respectively. The projection's +0.0485 difference from canonical missed the predeclared +0.05 threshold and it trailed the direct judge; it is not promoted. The canonical score and human consensus each reached their ceiling on 24 of 49 stories. The shared-rater, title-display, public-source and possible training-exposure limits are material; this is coherence, not whole-system literary quality.

The [cross-panel confidence diagnostic](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-confidence-ranking-diagnostic-20261216/README.md) compares already-published pair decompositions across three coherence and plausibility panels. The projection mainly ordered canonical ties while retaining most observed strict canonical errors; the paired comparisons share stories and are not a population estimate or a promotion.

The [matched English-poetry imagery study](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-poetry-imagery-matched-20261215/README.md) found the six-question image score at its ceiling for 23 of 24 strictly compared poems, with ties on 11 of 12 pairs. The two-order pairwise comparator did not meet its improvement screen. A post-hoc confidence projection distinguished more poems but did not improve agreement on these 12 pairs. One planned pair remained held and the small reader sample was partly exposed before continuation; none of these methods is promoted.

The [27-poem on006648 sensory-reader study](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-poetry-sensory-reader-20261216/README.md) compared six CWR image leaves, direct vividness, a sensory-specificity candidate and word count on 351 strict reader-mean pairs. Sensory specificity scored 0.540 versus 0.534 for CWR, 0.610 for direct vividness and 0.540 for word count, missing its predeclared screen; CWR reached its ceiling on 26 of 27 poems. The poems are held-out items from an already studied source and potentially the same reader pool, so this is development evidence rather than independent confirmation.

The [28-poem on006648 imagery follow-up](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-poetry-imagery-expansion-20261221/README.md) gave direct vividness 0.565 ordering credit versus 0.512 for the six-leaf CWR image score and 0.541 for word count on 377 strict reader-mean pairs. Direct-minus-CWR (+0.053) narrowly met the pre-specified exploratory screen and a confidence projection met its secondary screen, but both bootstrap intervals included zero and the study reuses the previously exposed source and reader pool. A [post-hoc same-verdict sensitivity](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-poetry-confidence-patterns-expansion-20261221/README.md) found three saved verdict patterns of 17, 10 and 1 poems; within 180 strict same-pattern pairs, the two-imagery-leaf confidence projection scored 0.608 versus 0.578 for direct vividness and 0.553 for word count, weaker than the earlier 27-poem panel and with intervals including zero. A [sentence-level Cardillo ablation study](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/cardillo-sentence-imageability-ablation-20261221/README.md) compared selective substitution with direct imageability judgment on 44 matched sentences: ablation scored 0.652 versus 0.638 for direct on 940 strict pairs, but the +0.013 overall difference missed the +0.05 threshold and ablation was slightly below direct in the motion-metaphor cell, so its exploratory screen failed. Neither study supports independent confirmation, whole-system superiority or a canonical scoring change.

The [binary presence versus graded vividness diagnosis](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-poetry-imagery-presence-vividness-20261221/README.md) found the six-leaf image score collapsed to three verdict patterns and two distinct scores on both the 27- and 28-poem on006648 panels, with 26/27 and 27/28 at ceiling. Counting YES leaves scored 0.389 and 0.459 against reader means, below chance; direct vividness scored 0.610 and 0.565 versus canonical 0.534 and 0.512. Among canonical-tied pairs, direct vividness earned 0.594 and 0.557 ordering credit, showing reader-aligned ordering the binary gates cannot express, though word count was also above chance. This is a post-hoc miss diagnosis; no candidate is promoted.

The [individual-reader extension](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-poetry-confidence-reader-expansion-20261223/README.md) found a small, uncertain confidence advantage over direct vividness on 28 poems: +.0111 [−.0608, +.0835]. The [four-panel imagery comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-poetry-image-components-20261223/README.md) found a larger gain from separating imagery from other language criteria on 23 Chaudhuri poems, but the two imagery criteria together still trailed word count and direct vividness there.

On [47 same-strategy PsychDepth pairs](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/psychdepth-strategy-20261223/README.md), CWR scored .506 against five readers, versus .621 for adapted PDS and .637 for word count. These are retrospective comparisons on previously opened data; no scoring change follows.

The poetry confidence scoring-step analysis separated ranking from calibration on the same two exposed panels. The six-leaf confidence projection raised ordering credit from .534 to .692 on 27 poems and from .512 to .592 on 28 poems by resolving canonical ties. It preserved all 26 and 27 strict canonical decisions, including errors. Its mapped mean absolute error (.237 and .265) was below canonical (.306 and .332) but above direct vividness (.127 and .148) and the midpoint (.188 and .173). See the corrected intervals above. These panels share a source and reader pool; no scoring change follows.

The [effect-domain diagnostic](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-shared-character-effect-20261215/README.md) gives a warning against a universal reweighting: on 63 strict reader-interestingness pairs, effect-only credit was 0.611 versus 0.730 for full CWR, whereas an earlier [PsychDepth analysis](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-psychdepth-domain-dimensions-20261215/README.md) favored the effect domain descriptively on five reader dimensions. Both are post-hoc, overlapping and exposure-qualified analyses. The domain values reuse full-rubric judgments and exclude overall penalties; they do not establish the performance of a separately prompted effect-only judge.

In the [Stories in the Wild reader pilot](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-sitw-reader-pilot-v1/README.md), 17 of 18 selected stories had numeric CWR scores. Within-prompt reader-liking pair credit, equally weighted across five prompt groups, was 0.667 for CWR, 0.593 for a direct evaluator and 0.687 for word count. The ladder candidate reused the same verdicts and changed none of the available scores. These previously exposed development data share stories and possibly readers; the 20 evaluable pairs are not independent and do not establish a general ranking. Omitting one group changes the sign of CWR's difference from word count. The report also gives pair-weighted sensitivity and denominators.

The [cross-form revision exercise](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-revision-feedback-cross-form-v1/README.md) compared generic and CWR-guided revisions of six selected AI-generated roots: two short narratives, two poems and two novel excerpts. Two blinded agents favored the CWR-guided revisions for voice in four cases and overall in two. A possible causal gap in one guided revision was separately corroborated as an interpretation, not a proven contradiction. These are agent reviews of a small selected synthetic sample, not human validation or a general revision-utility claim.

The [OpenMEVA continuation comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/openmeva-roc-matched-development-v1/REPORT.md) gave equal-opening pair credit of 85.6% for CWR, 70.8% for a direct rating and 49.1% for word count on 38 common strict-reference pairs. Two of 25 CWR continuations were provisional. In a separate [saved-reference choice sensitivity](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/openmeva-reference-choice-v1/REPORT.md), the CWR–direct difference ranged from 0 to +25.33 percentage points on 42 available pairs, counting reference ties as half credit. Five shared openings and previously exposed development sources limit these results; the candidate projection changed no scores.

The [IDEST comprehensibility comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/idest-comprehensibility-development-v1/REPORT.md) found pair credit of 48.6% for the CWR module, 65.9% for direct comprehensibility and 54.8% for inverse word count on 251 common strict-reference pairs. CWR tied 210 pairs; one of 24 planned cases remained held. [Missing-case outer bounds](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/idest-missing-case-bounds-v1/REPORT.md) leave CWR below the direct comparator even under favorable per-pair assumptions, while its comparison with inverse length remains unresolved. These selected translated micro-stories measure comprehensibility, not overall literary quality.

The [Shared-Character matched comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/shared-character-matched-development-v1/REPORT.md) found interestingness pair credit of 73.0% for CWR, 63.5% for a direct judge and 55.6% for word count over 63 common strict-reference pairs. Within conditions CWR agreed on 5 of 10 pairs; a [sensitivity analysis](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/shared-character-sensitivity-v1/REPORT.md) found the pooled CWR–direct difference vanished when the same-setting group was excluded. Twelve selected stories and possibly shared readers limit inference; the frozen ladder made no score changes. A [post-hoc length-disagreement analysis](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/shared-character-length-disagreement-v1/REPORT.md) found CWR matched reader direction on 18 of 26 pairs where it and word count ranked oppositely; these pairs share stories and do not establish a causal length effect.

The [Shared-Character score-distribution supplement](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/shared-character-score-distributions-v1/REPORT.md) describes distinct values, ties and CWR near-extremes in those same 12 predictions. The CWR and direct scales have different resolution; their tie counts do not establish comparative accuracy.

The [synthetic reading-friction diagnostic](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/idest-synthetic-friction-v1/REPORT.md) compares repeated CWR and friction judgments on AI-written passages. A blind agent review found the non-clear explanations plausible but qualified; the exercise supplies no human labels or evidence of actual reader delay.

The [IDEST confidence exploration](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/idest-confidence-probability-exploration-v1/README.md) gave 59.0% pair credit on the same 251 pairs by treating verdict confidence as a probability, versus the original 48.6%. This was chosen post hoc and confidence is uncalibrated; it is not an adopted score or independent confirmation. A [within-source holdout](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-idest-comprehensibility-holdout-20261214/README.md) met its practical ranking screen, but a later source-distinct [CLEAR screen](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-clear-literary-readability-20261216/README.md) did not reproduce that result. CLEAR measures teacher-estimated student reading ease rather than the same reader-rated construct; neither result establishes general literary-quality improvement.

The [RA64 saved-reference sensitivity](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/ra64-reference-composition-v1/README.md) examines choices among existing research-assistant ratings for 64 previously opened records. CWR's lead over the three historical comparators persists across the specified rating choices, but its size varies; the saved candidate does not improve consistently. The historical methods used different contexts and scales, and the exact ranges are not confidence intervals or prospective confirmation.

The [selected MFA preference comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-mfa-selected-preference-development-v1/README.md) found CWR agreed with 15 of 24 expert ballots and 81 of 160 nonexpert ballots across eight pairs selected for complete saved scoring. Expert and nonexpert majorities agreed on four pairs. The baseline and ladder scores were identical. Shared material, possible shared raters, unknown prior reference exposure and availability selection limit this development comparison; it is not prospective confirmation.

## Synthetic comparator stress test

The [synthetic focal-state diagnostic](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-state-change-diagnostic-20261217/README.md) found that an explicitly focused transition count distinguished three changing-versus-unchanged pairs, while the existing seven-question score tied them. A fourth pair was excluded after independent agent review found an ambiguous focal state. These project-authored examples and differing constructs test a narrow factual skill, not literary quality or human alignment.

The [narrative-pressure interaction screen](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-narrative-pressure-screen-20261217/README.md) was held before scoring. Eight of twelve planned synthetic calls produced locally verified receipts; seven passed strict response validation, while the structured response for the fourth case quoted a passage with altered word-initial capitalization and failed exact-quotation validation. No keys were opened, no score exists, and the eight allocated lanes were not released or resent. The incomplete attempt provides no comparative evidence.

The [synthetic TTCW procedure-products stress test](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/ttcw-procedure-products-synthetic-stress-v1/README.md) compares 28 of 32 planned responses. The candidate retained 93 of 117 historical YES decisions and abstained more often; the small, dependent panel has no human reference and does not establish a quality improvement.

A [repeat-prevalence sensitivity](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/ttcw-repeat-prevalence-sensitivity-v1/README.md) reproduces nominal kappa from the disclosed repeat tables; the candidate has more matching abstentions and fewer matching assessed judgments. Neither agreement nor kappa establishes accuracy.

## October Sol comparisons and selected repeats

The completed October collections add contemporary expert and reader comparisons
under their frozen conditions. They are development or selected-set descriptions;
their populations, reference constructs and available cohorts remain separate.

| Evidence | Matched scope | Descriptive result and limit |
| --- | --- | --- |
| [TTCW initial expert comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-sol-ttcw-initial-development-20261026/README.md) | Same 28 stories across all five scalar methods; all 12 plot groups. | HBQ Spearman `0.712` versus TTCW14 `0.423` on this shared set. HBQ has 29 numeric banks among 36 planned stories; the registered 33-shared-story requirement is unmet. No HBQ superiority interval or winner claim follows. |
| [Dryad reader comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-reader-reference-descriptive-v1/README.md#dryad-selected-exposed-dev30) | Same availability-selected 27 stories from DEV30. | HBQ rho is `0.064` for well written and `0.197` for enjoyed; Oregon is `0.469` and `0.443` on those same stories. Missingness and reader reuse limit inference; pair-specific contrasts use their own separately reported cohorts. |
| [Kyoto reader comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-reader-reference-descriptive-v1/README.md#kyoto-fixed-12-stories-across-three-topics) | Fixed 12 stories across three topics. | HBQ rho is `-0.007` for enjoyment and `-0.074` for pleasing style; TTCW14 is `0.223` and `0.188`. The lexical-token-count control is `0.821` and `0.627`. These full-12 points are available, with no estimated confidence interval. Secondary 11-story diagnostics cannot replace missing full-12 comparator results. The ladder projection establishes no gain. |
| [Selected TTCW repeats](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-sol-ttcw-selected-repeats-20261026/README.md) | Two complete HBQ banks; scalar comparisons across three stories overall. | Raw leaf agreement is `338/356` (`94.94%`), kappa `0.914`; all seven available comparator scalar comparisons are unchanged. Leaves within a bank are dependent, and exact evidence sets match for only `9/356` leaf pairs. This supports a scoped repeat description, not population reliability or human validity. |

The [within-generator TTCW supplement](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-ttcw-within-generator-association-v1/README.md)
qualifies the overall result. Within the same 28-story cohort, HBQ's expert-reference
rho was `-0.212` for Claude stories (10 works), `0.228` for GPT-3.5 (10), and
`0.571` for GPT-4 (8); TTCW14's respective values were `0.162`, `0.286`, and
`0.503`. These small, availability-conditioned subgroups have ties and shared plots,
with no estimated confidence intervals. They do not establish a uniform
within-generator signal, method superiority, or an explanation for the overall rho.

The [portable measurement matrix](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-measurement-matrix-v1/README.md)
projects these existing results into 199 metric-family rows with source pointers,
cohort denominators, distributions, uncertainty status and provenance. Its command
regenerates the matrix from public aggregates and metadata, without private stories,
individual ratings or runtime stores. It estimates no new statistics. Missing-outcome
bounds remain distinct from confidence intervals, and missing operational counters
remain missing. Canonical scoring and candidate promotion are unchanged; the wider
alignment, cross-form and release program remains in progress.

The [retained TTCW position description](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-retained-position-descriptive-v1/README.md)
finds 37 first-position and 35 second-position selections among 72 saved judgments.
The expert-higher story was selected 31/36 times when first and 30/36 when second.
This post-hoc split uses the same 36 pairs across 12 plots; it does not establish
a causal or general position effect. The reference comes from existing test ratings,
not direct human preference ballots, and same-order repeats remain unavailable.
An exploratory longer-story baseline matched the expert-derived direction in 10
of 35 non-tied pairs; the judge matched that direction in 59 of 70 corresponding ordered
judgments. Those repeated orders and shared plots are dependent development data.
On the fixed 28-story cohort shared by all five scoring methods, an exploratory
whitespace word-count baseline has expert-reference rho `-0.600`. This association
does not establish a causal length effect, and the cohort contains shared plots.
Selecting shorter stories post hoc gives rho `0.600` versus HBQ's `0.712`; a
paired plot-resampling sensitivity range for the difference is `[-0.111, 0.374]`.
The range is conditional on the incomplete, already-opened cohort and does not
establish superiority or satisfy the original missing-data gate.
Within that cohort, the 22 same-plot pairs across 10 plots show HBQ matching the
expert-derived direction 20 times; TTCW14 matches 15 times with one tie, and the
post-hoc shorter-story rule matches 14 times with one tie. Pairs share works and
the comparison remains descriptive.
Kyoto's positive lexical-count associations and TTCW's negative word-count
association use different counting rules and different reader and expert-reference
constructs. Neither direction supports a general rule that length causes quality.

The separate [accepted-request operations snapshot](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-reader-repeat-operations-v1/README.md)
reports saved token and native timing counters for 808 Dryad, 321 Kyoto and 56
selected-repeat requests. It excludes failures and resource waits, counts shared
ladder parents once, and supplies no full-cost, throughput or quality-efficiency
claim. The earlier matrix retains its original efficiency-not-reported snapshot.

## HF32 frozen-candidate human-reference pilot

The [closed HF32 aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/f4a0891f1e7e8ad531414607bac0288dbb51453a/evaluation-results/hbq-hf32-frozen708-human-reference-v1/README.md)
retains 32 human-referenced works and all 736 planned request positions: 730
accepted and six unadmitted/no-resend. HBQ has 27 complete, scored banks and five
incomplete banks; TTCW14 has 26 complete numeric scores and six partial-abstention
cases. The previously frozen candidate changes no verdicts in the 27 complete HBQ
banks, so its scores equal the historical projection of those same raw banks.

All three methods share 19 paired works on each human-reference axis. Expert
creativity mean-of-two Spearman rho is `0.293140` for historical/candidate HBQ and
`0.232532` for TTCW14. Nonexpert creativity median rho is `0.390412` and `0.364687`
respectively. These paired subsets are missing 13 of the fixed 32 works; marginal
correlations retain their different available cohorts.

The HBQ-minus-TTCW14 differences are `0.060608` for the expert axis and `0.025724`
for the nonexpert axis. Their conditional work-tuple sensitivity ranges are
`[-0.410391, 0.540865]` and `[-0.324648, 0.398170]`, both crossing zero. The 2,000
joint draws preserve duplicate multiplicity; all draws were defined and none were discarded.
These are conditional sensitivity ranges, not population confidence intervals
or cluster-aware uncertainty. The pilot supports no candidate promotion,
superiority, causal or general winner claim. Historical native qualifications
and retained failures remain explicit; no new human labels or independent human
validation are inferred.

## Retained cross-form diagnostics

The [completed descriptive campaign](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-retained-crossform-descriptive-v1/README.md)
retains eight AI-generated families and 24 variants across short narratives,
bounded work segments and free-verse poems. Initial Sol HBQ scalar coverage is
10/12 narratives, 6/6 segments and 6/6 poems. Complete three-cycle HBQ results
exist for one sentinel in each form; their sparse coverage limits reliability
claims. The package reports distributions, method agreement and pair-order
behavior with the original planned and observed denominators.

The original campaign has no accepted synthetic oracle or candidate arm. A later
retrospective AI review narrowly admitted one consequence triad for a future,
separately frozen diagnostic; seven triads remain unadmitted. That review supplies
no human votes or defect-detection accuracy result, and does not change the
original campaign's admission. Historical admission qualifications remain
separate from current native attestation; physical-contact cardinality is
unproven. These are descriptive diagnostics, with no rubric or candidate promotion.

The [native poetry diagnostics](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-poetry-native-descriptive-20261101/README.md)
extend this descriptive coverage to 24 AI-created poems in eight designed families.
Twelve prespecified sentinel poems supply 36 full-bank profiles across three
cycles: 35 banks are complete, 29 supply eligible HBQ scalars, six remain
ineligible and one is unavailable. Comparators cover all 24 poems initially;
concordance uses only matched eligible artifacts within each form and cycle.
Undefined correlations stay undefined. Repeat contrasts share poems and retain
their historical configuration differences. The package preserves the original
local report failure and its closed-input recovery, with no new judgments,
human-quality oracle, human-alignment claim or candidate promotion.

The [long-form saved-state comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-sol-longform-saved-state-contrast-20261029/README.md)
compares two retained passes on one novella: 132 of 139 matched leaf states agree
(94.96%; kappa 0.8272). The planned tail has 155 leaves; 16 unmatched leaves remain
missing. Its 85.16%–95.48% agreement bounds describe missing outcomes, not sampling
uncertainty. Historical runtime and transport differ, so this is a descriptive
saved-state contrast with no identical-runtime or human-quality claim.

## Revision utility

In the [six-pair comparison of targeted and overall judgments](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-revision-feedback-cross-form-v1/README.md#did-passing-the-targeted-question-predict-a-better-revision), only one pair received different targeted verdicts. The guided revision passed, yet both presentation orders and the blinded reviewer preferred the generic revision overall and for voice. The other five pairs passed in both conditions. These are judgments of synthetic revisions, not changes measured against a common original or human preferences.

The [review-flag repeatability study](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-review-flag-repeatability-20261223/README.md) found that 95.2% overall agreement on one story could coexist with only 71.1% recurrence of NO judgments. Requiring two of three readings raised recurrence to 73.5% in that arm. The two historical multi-story cohorts had more frequent NOs and over 92% recurrence. These figures concern which questions a writer might revisit, not whether a revision helps.

The [later-cycle revision diagnostics](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-revision-utility-later-cycles-v1/README.md)
show no consistent CWR-feedback advantage over strong generic feedback on the two
clean development roots. The qualification-selected subset covers three roots
(story, excerpt and poem), three arms and two dependent cycles: 18 complete banks
and 432 saved Sol requests. The excerpt's six banks retain a separate execution
exception; they supply no clean replication. On the clean story/poem roots,
CWR-minus-generic HBQ, holistic and compact means are zero. Mean direct choice is
0.5, but AB/BA orders disagree in both cycles, so that mean is not stable ties.
The original twelve-root program remains incomplete. This result is neither
held-out confirmation nor evidence of human utility or a promoted feedback method.

The earlier [four-item held-back study](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/cwr-guided-revision-gain-v6-heldout-result-v1/README.md) compared CWR-guided revisions with revisions given a generic instruction but **no feedback**; Sol and Grok model judges gave guided revisions higher mean scores on three of four endpoint/instrument cells and equal scores on one. This is not a comparison against a strong generic critique or a human preference result. In a later [four-passage synthetic pilot](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-synthetic-revision-utility-20261216/README.md), CWR-informed critique was compared with a separate generic critique: two pairs were unchanged and identical, generic won both display orders on one, and one was order-dependent. The prespecified CWR advantage screen failed. A post-hoc comparison against originals favored each original over each of the three changed versions in both orders. Both studies are small and model-judged, so neither establishes a general revision benefit or harm.

The [CLEAR literary-excerpt screen](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-clear-literary-readability-20261216/README.md) did not confirm the previously promising comprehensibility-confidence projection. On 30 matched excerpts and 435 pairs of teacher-derived reading-ease estimates, pair credit was 0.461 for the projection, 0.476 for canonical CWR, 0.479 for a direct judge, 0.625 for Flesch Reading Ease and 0.547 for inverse word count. CWR and the projection were near their ceilings on 28 of 30 cases. This is a narrow educational reading-ease target on public material, not a general literary-quality or independently verified student-comprehension result.

## Headline findings

| Finding | Status | Public result | What it supports |
| --- | --- | --- | --- |
| Direct HANNA anchors and ordinal thresholds still show weak rank alignment. | **Negative / bounded** | [V15 Grok TRAIN](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v15-rank-discrimination-v1/GROK_TRAIN.md) and [matched Sol](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v15-rank-discrimination-v1/SOL_TRAIN.md) | Across 48 TRAIN stories / 24 unequal prompt groups / 96 cells per endpoint, mean item-level Spearman changed from `0.203` to `0.173` on Grok and `0.167` to `0.264` on Sol. Thresholds helped Sol but not Grok; all four MAEs were worse than fixed-three. This is a reference-free development experiment, not the original HANNA per-prompt estimator or a full-CWR result. |
| The completed 330-cell multisample panel is repeatable but does not validate HBQ human alignment. | **Negative / bounded** | [Multisample aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-multisample-repeatability-v1-completed-result-v1) | Across 11 stories / 10 prompt clusters / five repetitions, HBQ's descriptive pooled rho was `-0.041`; NAPLAN and Cambridge were about `0.626` and `0.629`. HBQ combines six original-version and five later-version stories, without mixing versions within a story. Cohort differences are not version effects; repeatability is not quality. |
| HBQ-RS repeated consistently on the complete, authorized *The Part That Arrives First*, while retaining more headroom than the comparison rubrics. | **Positive** | [Established-rubric repeatability v4](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/the-part-that-arrives-first-repeatability/established-v4) | On one story across five HBQ runs, the score averaged `90.6764`; 162/178 leaves agreed in all five runs. NAPLAN and Oregon implementations were perfectly repeatable but ceiling-bound. |
| The tuned child20 HANNA prompt improved on the then-held-out Fresh96 confirmation for both Grok and Sol. | **Bounded** | [Paired confirmation](#fresh96-confirmation-the-retained-smaller-edit-holds-on-sol) | Across 32 items / 16 prompt groups, MAE fell `28.65%` on Grok and `17.95%` on Sol, measured separately with identical frozen payloads. This supports the opt-in development profile, not automatic runtime promotion or general literary validity. |
| The unchanged child20 prompt reduced development MAE on both Grok and Sol, but did not beat a constant-3 diagnostic. | **Bounded** | [V12 Grok](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v12-development-grok-result-v1) and [matched Sol](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v12-development-sol-result-v1) | Across 13 development items / 7 groups / 26 cells per endpoint, paired equal-group MAE fell `31.87%` on Grok and `15.62%` on Sol. Sol improved six groups but only 2/6 item-level rank correlations. These are fresh calls on an existing development split, not new confirmation or general ranking success. |
| The unchanged child20 prompt again reduced Grok TRAIN error, but remained worse than a fixed-3 diagnostic and did not improve descriptive ranking. | **Bounded** | [V13 remaining TRAIN expansion](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v13-train-expansion-result-v1) | Across 44 remaining TRAIN items / 22 unequal groups / 88 cells, equal-group MAE fell `27.62%` (19 wins, 3 losses). Fixed-3 MAE was lower by `0.114899`; child20 improved only 2/6 item correlations and declined on all 6 group-mean correlations. This is development evidence, not confirmation, a Sol result, promotion, or general ranking success. |
| Optuna calibration reduced TRAIN cross-validation error, but did not broadly improve ranking. | **Bounded** | [V13 calibration](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v13-train-expansion-v1/CALIBRATION.md) and [aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v13-train-expansion-v1/calibration-result.json) | On 44 stories / 22 held-out prompt groups, MAE fell `15.98%` and was `3.54%` below fixed-3. Only 2/6 rank correlations improved. This used existing Grok scores with no new model calls; it is calibration research, not a validated new prompt or runtime profile. |
| One independently verified DSPy descendant changed only the instruction and moved the four-item TRAIN pilot, with endpoint-separated results and a larger Sol movement than Grok. | **Bounded** | [V14 DSPy TRAIN pilot](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v14-dspy-train-pilot-result-v1) | On the same 4 items / 4 groups / 8 cells per endpoint, Grok MAE moved `0.625` to `0.611111` (`2.22%`; 1 win, 2 ties, 1 loss), while Sol moved `1.163889` to `1.070139` (`8.05%`; 3 wins, 0 ties, 1 loss). The prior V11 child20 value was `0.708333`, a `0.083333` control-run shift. No ranking statistic was measured; this remains in-sample development evidence without confirmation, generalization, selection, promotion, runtime, or pooling authority. |
| The DSPy instruction reduced broader TRAIN error on both Grok and Sol. | **Bounded** | [V14 DSPy TRAIN expansion](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v14-dspy-train-expansion-result-v1) | Across 44 additional stories / 22 groups / 88 cells per endpoint, MAE fell a further `14.90%` on Grok and `12.41%` on Sol. Grok's new prompt beat fixed-3; Sol's did not. Ranking was mixed. These matched TRAIN measurements do not establish confirmation or general literary validity. |
| The DSPy instruction reduced error on a separate V12 development panel at both endpoints, but calibration and rank limits remain. | **Bounded** | [V14 DSPy development checkpoint](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v14-dspy-train-pilot-v1/DEVELOPMENT.md) | Across 13 development items / 7 groups / 26 cells per endpoint, Grok MAE moved `0.964286` to `0.763889` (`20.78%`; 5 wins, 2 losses) and Sol moved `1.190873` to `0.960714` (`19.33%`; 7 wins). Fixed-3 was `0.765873`: near the Grok DSPy result and better than both Sol candidates. Grok rank was higher in 2/6 dimensions; Sol was higher in 5/6 items and 4/6 groups. Coverage and endpoints remain separate; this is not confirmation or general ranking evidence. |
| On four held-back items, CWR-guided revisions scored higher than revisions made without feedback under model judges. | **Bounded** | [Four-item revision result](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/cwr-guided-revision-gain-v6-heldout-result-v1) | Guided-minus-no-feedback means: Sol `+1.00` holistic / `+0.75` compact; Grok `+0.75` / `0.00`. The control was not generic editorial critique, and these are model scores, not human utility. Later stronger-critique comparisons are mixed or negative. |
| The original full-rubric Fresh88 generated-only HANNA comparison did not establish alignment. | **Negative** | [Primary reconstruction](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-v3-fresh88-analysis-v1) and [overlap views](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-v3-fresh88-overlap-analysis-v1) | Across 80 generated stories, the six-dimension macro Spearman was `-0.036142466350769044`; several dimensions were negative, including Surprise at `-0.2427665637523263`. Later prompt-level MAE gains do not retroactively validate this result. |
| Mapped-HBQ calibration did not demonstrate feature value beyond learned TRAIN target priors. | **Negative** | [Development calibration](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-v3-fresh88-analysis-v1/DEVELOPMENT_CALIBRATION.md) | Across 48 TRAIN items / 24 leave-one-group-out folds, ridge mapped-score MAE was `0.620607`, but a post-hoc no-feature prior reached `0.544950`. The prior is not a frozen arm or selector, yet it blocks a feature-value claim. This provider-free diagnostic changes no rubric weight, canonical score, runtime, promotion, or confirmation access. |
| A DSPy descendant improved the Grok development objective but reversed on the unchanged Sol check. | **Negative** | [Balanced held-out evaluation](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v4-balanced-dspy-heldout-eval-v1) and [executor](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v4-balanced-dspy-heldout-exec-v1) | `candidate-0ca942ad28cb4104` reduced Grok MAE from `1.069444` to `0.875` across four disjoint development groups, then increased Sol MAE from `1.368056` to `1.427778` across two matched groups. This is model-specific development improvement, not cross-endpoint gain. |
| QPC1's isolated figurative leaves passed everything and distinguished nothing. | **Negative** | [QPC1 aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-qpc1-figurative-treatment-v1) | 105/105 accepted verdicts were `YES`; the result blocked a split, reweight, or new density owner. |
| Full-rubric QPC24 separated the public control strongly but found only limited stable separation between the private drafts. | **Bounded** | [QPC24 V5 aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-qpc24-two-pass-product-confirmation-v5-public-result-v1) | Six complete 221-leaf passes; four differing leaves among 189 leaves stable in both author-original and GPT-5.6 Pro rewrite repetitions. |
| Four small wording repairs survived development, disjoint confirmation, and review without changing ownership or influence. | **Positive** | [Validation and repair journey](VALIDATION_AND_REPAIR_JOURNEY.md#repair-became-a-portfolio-not-a-reflex) | Recurrence/applicability, explicit excerpt scope, figurative semantic hinges, and material-context line breaks changed; IDs, owners, weights, and bundle influence did not. |
| The current *Gray Blood* work-in-progress manuscript rebaseline completed at full declared fidelity. | **Bounded** | [QPC24 V9 full-book aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-gray-blood-full-book-qpc24-rebaseline-v9-public-result-v1) | HBQ-RS `1.2.1`, CWR runtime `1.2.3`, 150/150 binary calls, 3,406 positions, no sampling, and no rubric promotion. The GPT-5.6 Pro rewrite scored `+10.2167` above the author-original under this protocol; bounds are non-statistical, with 8 units / 1,817 positions versus 7 / 1,589. |

## Current development checkpoints — descriptive readouts, no promotion

The [V17 standalone Sol replication](#v17-standalone-sol-replication)
is complete; its paired Grok run remains incomplete after quota exhaustion.
The later [WPB collection](#wpb-terminal-collection) has all 129 Grok
measurements and a reproduced frozen selection. The bounded [matched Sol
completion](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-wpb-sol-completed-result-v1/README.md)
now settles all 129 Sol cells (125 new and four preserved) against that
unchanged selection. Its Sol macro chosen-over-rejected accuracy is `0.580952`
on 105 TRAIN pairs and `0.458333` on 24 DEV pairs. This remains
development-screening evidence: confirmation is closed, the result is not full
HBQ, native admission is not claimed, and provider contact cardinality remains
unproven. The published September 12 [selected Dryad checkpoint](#dryad-source-and-full-hbq-preparation)
records 279/2,300 Grok requests and complete Sol collection; Sol stories 19 and
42 fail the unchanged coverage floor. Later recovery work preserves original
attempts and completed results. An incomplete campaign does not establish an
alignment result.

The [full-tree family-weight diagnostic](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-family-weighting-v1)
completed 3,072 provider-free Optuna trials over 48 TRAIN stories across 24
leave-one-prompt-group-out TRAIN folds. Fitted pooled Spearman remained negative (`-0.105024` to
`-0.092254`) and equal-group MAE worsened (`0.973766` to `0.991439`). Independent
reconstruction matched every out-of-fold score. This compares the rescaled
final HBQ score against the mean human rating; it does not support new runtime
weights or competitive human alignment.

These packages preserve the next questions, gates, and bounded descriptive
readouts. None authorize a rubric, model, or runtime promotion.

- [HANNA optimizer v3](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v3), [native-subscription v4](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v4-native-subscription-v1), [native execution v4](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v4-native-subscription-exec-v1), [native admission v4](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v4-native-admission-v1), the [lean development pilot](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v4-lean-development-v1), and the [33-pair Grok/Sol readout](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v4-grok-sol-readout-v1): all 65 Grok development cells completed with verified native envelopes and provider-free admissions. The original Sol schedule settled at 33 successful local lifecycles plus two immutable terminal exclusions; two versioned same-group descendants then completed without resend. Sol evidence remains `local_lifecycle_verified_native_endpoint_contact_cardinality_unproven`. Across 33 matched frozen pairs, the descriptive mean absolute difference is `0.4392` over `172` covered pair-by-dimension observations; this is not agreement, interchangeability, provider ranking, alignment, selection, generalization, confirmation, or revision-gain evidence. Real Optuna `4.9.0` search and DSPy `3.3.1` descendant generation have run development-only over independently verified persisted evidence. The later [balanced held-out evaluation](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v4-balanced-dspy-heldout-eval-v1) completed 44 Grok cells across four prompt-group-disjoint development groups and 22 unchanged-candidate Sol cells across two matched groups. Its Grok-selected descendant improved Grok MAE but reversed on Sol. Subsequent [three-group development](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v5-f20-nextwave-grok-score-result-v1), [broader development](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v5-f20-broader-development-grok-result-v2-v3-exec), and frozen [confirmation](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v5-f20-confirmation-freeze-v1) produced endpoint-separate improvement readouts; the [Grok confirmation replay](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v5-f20-confirmation-grok-replay-v2-native-json-normalization) and [Sol final-message recovery](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v5-f20-confirmation-sol-reconcile-v3-final-message) are measurement-only. Neither optimizer has runtime authority.
- [Desc18 Fresh96 development](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v9-desc18-broad-replication-sol-veto-result-v1) tested `broader-nextwave-20-missing_evidence_not_no-referent-evidence` unchanged across 32 public/open items and 16 prompt groups. Grok equal-group MAE moved from `0.7951389` to `0.7795139` (`1.965%` reduction); after that choice was frozen, the separate Sol veto moved from `1.1751736` to `1.0699653` (`8.9526%`) with `384/384` coverage flags true. The real Optuna grid completed `12/12` trials and DSPy recorded two replay-derived examples with zero LM calls. This is open development evidence only: endpoints are not pooled, native contact cardinality is unproven, and there is no new confirmation, generalization, promotion, or runtime claim.
- [CWR-guided revision gain](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/cwr-guided-revision-gain-v1), its reviewed [lean v2 pilot](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/cwr-guided-revision-gain-v2-lean-pilot), and [V9 historical-input replay result](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/cwr-guided-revision-gain-v2-live-exec-v9-historical-input-replay-result-v1): 40 endpoint judgments are independently recomputable only from the exact completed external V7 evidence root plus the pinned historical V6 executor; they include 16 guided-control and 32 arm-baseline comparisons. Guided-control means are positive for both endpoints: Sol `+2.25` holistic / `+2.25` compact and Grok `+1.75` / `+1.50`. Endpoints remain separate; Sol contact cardinality is unproven, and this establishes neither provider ranking nor generalization.
- [V14 matched Grok-primary/Sol development results](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v14-dspy-train-expansion-result-v1/README.md#what-this-says-about-development-judges) and the [separate DEV checkpoint](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v14-dspy-train-pilot-v1/DEVELOPMENT.md): actual receipt-derived 88-cell-per-endpoint TRAIN and 26-cell-per-endpoint DEV comparisons. Payload bytes match within each panel, while coverage and rank differ across endpoints; this supports separate Grok-primary development and Sol validation, not interchangeability or speed claims. The [historical public-synthetic screen](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-grok-sol-current-matched-v1) remains optional pre-execution context.
- [Flash-Next planning](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-supplemental-providers-flash-next-v1) and its [Linux portability diagnostic](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-supplemental-providers-flash-next-linux-portability-v1): planning and self-integrity evidence only; native Linux execution, attestation, pairing, and promotion remain NO-GO.

<a id="hanna-prompt-development-and-held-out-confirmation"></a>

## HANNA prompt development and historical confirmation partition

Lower MAE is better. Grok-primary development selection was frozen before Sol
validation. Endpoint results were not pooled.

| Stage / endpoint | Prompt groups / cells | Baseline MAE | Descendant MAE | Outcome |
| --- | ---: | ---: | ---: | --- |
| Three-group development — Grok | 3 / development slice | `0.925926` | `0.750000` | `19.00%` MAE reduction. |
| Three-group development — Sol | 3 / matched slice | `1.252778` | `1.135185` | `9.39%` MAE reduction. |
| Broader development — Grok | 7 / development slice | `0.988095` | `0.738095` | `25.30%` MAE reduction. |
| Broader development — Sol | 7 / matched slice | `1.247619` | `1.067460` | `14.44%` baseline-to-descendant MAE reduction. |
| Fresh88 confirmation — Grok | 8 / 38 | `1.256944` | `0.937500` | `25.414%` MAE reduction. |
| Fresh88 confirmation — Sol | 8 / 38 | `1.426736` | `1.243924` | `12.813%` MAE reduction. |

The designated confirmation partition comprises 19 Fresh88 items, eight prompt
groups, and 38 endpoint-neutral logical cells; each endpoint ran its own frozen
38-cell schedule. The freeze source checks the committed candidate-selection
evidence before reconstructing the confirmation references into its local
schedule. The source ordering does not independently establish whether an
operator or selection process had previously accessed those references. The
partition was subsequently evaluated and is not unused confirmation for another
candidate. These measurements do not establish endpoint interchangeability,
runtime or prompt promotion, or general literary validity. The Grok baseline has two
cells with incomplete dimension coverage; both descendant cells are complete.
Native endpoint/contact cardinality remains unproven for both endpoints.
DSPy/Optuna remain development-only and have no runtime selection authority.

[Content-based overlap check](../evaluation-results/hanna-fresh88-order-v1/README.md#did-the-child-get-better-at-matching-scores-to-stories):
all 19 items matched the Fresh88 development analysis on story bytes,
prompt bytes and six reader means despite different IDs. Do not count
these as independent corpora. A constant 3 scored .795 MAE, lower
than either prompt on either endpoint. Most of the apparent error
reduction persisted under random within-prompt score reassignment.

[Fresh88 ordering follow-up](../evaluation-results/hanna-fresh88-order-v1/README.md):
Sol had one incomplete cell per arm. On the 16 stories fully covered by
both endpoints and prompts, dimension ordering credit changed by +.005
[−.141, .140] on Grok and −.153 [−.275, −.041] on Sol. Lower absolute
error did not establish a better way to select stories.

### Fresh96 confirmation: the retained smaller edit holds on Sol

The [frozen Fresh96 panel](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v10-fresh96-confirmation-candidates-v1)
compared the baseline with retained child20 on 32 items in 16 prompt groups from
the designated held-out split. Both endpoints received the same 64 frozen
payloads; no prompt was retuned after the Grok result. The local frozen schedule
contains reference targets. The constructor excludes targets from outbound
payloads, but the available evidence does not establish whether the targets
were exposed to an operator or selection process before evaluation.

**Exposure status, updated December 15, 2026:** The earlier [Fresh96 split
description](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-human-alignment-hanna96-fresh-split-v1/README.md)
describes both private partitions as unopened at the time of that package. The
32-item future-confirmation partition was subsequently used in the V10 studies
linked below and is not untouched confirmation for another candidate. Selected
reference means from 24 of the 25 reserve groups were later used in a development
analysis. A subsequent third-party-prediction comparison decoded rows containing
human-score fields for a story in the remaining group; those fields were not
independently reconciled to the original annotations. The reserve is therefore
not an unopened confirmation cohort. See the split description for the exact
exposure history. The split's `--verify` command reads the private freeze and
reconstructs targets; it is not a score-blind readiness check.

| Endpoint | Baseline MAE | Child20 MAE | Relative reduction | Group wins / ties / losses |
| --- | ---: | ---: | ---: | ---: |
| [Grok](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v10-fresh96-confirmation-grok-result-v1) | `1.045139` | `0.745660` | `28.6545%` | 15 / 1 / 0 |
| [Sol](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v10-fresh96-confirmation-sol-result-v1) | `1.350087` | `1.107813` | `17.9451%` | 15 / 0 / 1 |

Sol baseline coverage is 191/192 dimension flags; child20 is 192/192. The
baseline's flagged Empathy score remains in the frozen numeric-score MAE.
Grok coverage is complete for both candidates. These are separate
human-reference error measurements, not percentages of human agreement or
evidence that the two judges are interchangeable. They validate this prompt
comparison within Fresh96, not the original full-rubric HANNA correlation or
general literary quality. No runtime promotion follows automatically.

A [cross-prompt transfer check](../evaluation-results/competitor-interim-20261214/README.md#do-story-differences-help-beyond-a-transferred-rating-level)
found no exact story or prompt overlaps between these 32 items and the
88 earlier development records. Predicting the earlier generated stories'
reader average by dimension gave .456 MAE. Preserving each judge's pair
differences around those averages gave .481–.555 MAE. The constant
vector cannot rank stories. Neither centered prompt passed the screen.

A later deterministic calibration check is post-hoc context, not a tuned or
preregistered comparator. A fixed, non-fitted constant-3 predictor has MAE
`0.750000`: child20 is only `0.004340278` lower on Grok (`0.745659722`) and is
worse on Sol (`1.1078125`). The paired MAE reductions remain real, but they do
not establish general ranking success; every frozen numeric score, including
the false-coverage Sol Empathy score, remains included. This check made no
provider calls.

The [opt-in child20 development profile](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v10-child20-development-profile-v1)
publishes the exact frozen instruction and profile text with a provider-free
verifier. It does not change a runtime default or establish Flash-Next support.

## Held-back revision comparison

The [four-item held-back result](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/cwr-guided-revision-gain-v6-heldout-result-v1)
compares CWR-guided and no-feedback revisions using model-based holistic and compact
judgments. All 60 receipts replay: four Sol feedback, eight Grok revisions,
and 48 endpoint judgments. Guided-minus-no-feedback means are Sol `+1.00` holistic
and `+0.75` compact; Grok `+0.75` and `0.00`. These are score-point differences
on the holistic 1–7 and compact 1–5 scales, respectively. The compact Grok tie matters: this is a small,
endpoint-separated result, not universal revision superiority. Sol native
contact cardinality remains unproven.

## Exact HANNA generated-only result

Fresh88 is development evidence, not a held-out confirmation and not fresh
human judging. The primary slice contains 80 generated stories, excluding the
eight `Human`-labeled items from the 88-item corpus. Spearman intervals use
1,000 prompt-group-clustered bootstrap draws.

| HANNA dimension | Items | Spearman estimate |
| --- | ---: | ---: |
| Relevance | 80 | `0.095142690753166` |
| Coherence | 79 | `-0.1007272577837817` |
| Empathy | 80 | `0.03693678832042041` |
| Surprise | 80 | `-0.2427665637523263` |
| Engagement | 80 | `0.07538280924061605` |
| Complexity | 79 | `-0.08082326488270875` |
| **Unweighted six-dimension macro** | **80-story primary slice** | **`-0.036142466350769044`** |

The macro 95% interval is `[-0.15652275025323253,
0.10485700771548533]`; mean mapped-dimension coverage is
`0.8914680028129395`. Alternative descriptive aggregation did not rescue the
claim: the hierarchical dimension-to-macro estimate was
`-0.03775134336184484`, the unique 27-leaf overlap estimate was
`-0.09014775122983233`, and the occurrence-weighted 28-mapping estimate was
`-0.09215367277874827`. These views do not change verdicts, weights, or the
canonical HBQ score. See the bound
[machine-readable summary](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-v3-fresh88-overlap-analysis-v1/results-v2/summary.json).

## What changed besides repeatability

| Product change | Evidence-led conclusion |
| --- | --- |
| **Scope propagation** | The declared evaluation unit is rendered into judging context. A valid local issue remains a revision note unless proposition, activation, evidence, and materiality support a scope-level `NO`. Scene and chapter diagnostics do not average into manuscript scores. |
| **Quote-to-summary repair** | A non-verbatim but supported evidence item can be deterministically relabeled as a summary. That repair does not change the verdict, resend the prompt, or count as a new observation. |
| **Four-state handling** | `YES`, `NO`, `NOT_APPLICABLE`, and `CANNOT_ASSESS` remain distinct. Applicability and insufficient evidence are not partial failures or values to coerce into a binary result. |
| **Polarity** | Positive and reversed questions did not behave as interchangeable mirrors; averaging them did not improve the HANNA comparison. Positive wording remains canonical, with paired polarity only as an explicit diagnostic. |
| **Confidence** | Confidence remains visible diagnostic context. It does not reweight score or coverage, authorize promotion, or trigger automatic resampling; low-confidence allocation underperformed uniform allocation on the available repeat-consensus proxy. |
| **Content-treatment activation** | `modifier.style.authored_content_treatment_fidelity` activates only from an explicit treatment target such as directness, density, specificity, register, euphemism, or depiction scope. More explicit is not automatically better, and mature content does not activate it. |
| **Long-form/full-fidelity coverage** | A declared full-fidelity result keeps all applicable whole-work and local coverage. Diagnostic sampling is allowed only when labeled as sampling; the V9 rebaseline used none. |
| **Deterministic isolation and settlement** | Leaf judgments remain independent; aggregation, validation, and settlement are deterministic. A provider failure is not a craft verdict, a quote repair is not a replicate, and V9's zero-call validator correction is not a fresh evaluation. |
| **Ownership and leaf audit** | The public audit covers all 2,145 leaves and keeps one scoring owner per proposition. Its candidates are a review queue, not presumed defects; stockness remains owned by `no_default_metaphors`, while figurative density remains with purple-prose leaves. |

The normative boundaries are in [Judging](judging.md),
[Benchmarking](benchmarking.md), the
[leaf-decomposition policy](LEAF_DECOMPOSITION_POLICY.md), and the
[full-leaf structural audit](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-full-leaf-structural-audit-v1).
The [frozen audit reproduction guide](FROZEN_AUDIT_REPRODUCTION.md) explains how to verify its historical inputs after the current registry has changed.

## Protocol-scoped chronology

Scores below are not one continuous scale. They changed with rubric content,
prompt framing, reasoning level, scope, and accepted-verdict geometry.

### *The Part That Arrives First*

| Version | Rubric/prompt | Result direction | Meaning |
| --- | --- | --- | --- |
| Initial batching study (`4d93dcf`) | GPT-5.6 Sol; HBQ-RS `prose.short_story`; 178 leaves; five runs at batch 24 and all-in-one | Batch 24 averaged `89.59896`; all-in-one averaged `87.77456`, but all-in-one was more repeatable. | Batch shape affects both score and applicability; freeze it as part of the method. |
| Established-rubric v4 (`a46c2fc`) | GPT-5.6 Sol high; strict schemas; HBQ batch 32; five runs each | HBQ averaged `90.6764` with 91.01% all-five leaf agreement. Comparison rubrics were at or near their ceilings. | Positive repeatability and headroom evidence, not proof that one rubric is universally better. |
| QPC1 control (`8970e09`) | Seven isolated purple-prose leaves; five repetitions | Every control cell, like every Gray Blood cell, was 5/5 `YES`. | Negative discrimination result. |
| QPC24 control (`3e840f3`, evaluated at `4ce1204`) | Two complete 221-leaf `prose.novel` passes | 214/221 within-story agreement; strong stable separation from both Gray Blood drafts. | Useful control separation, not a matched-form score comparison: this is a complete public short story used as the control. |

The complete story is [owner-authorized for publication](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/the-part-that-arrives-first-repeatability/source.md).

### *Gray Blood*

| Version | Rubric/prompt | Result direction | Meaning |
| --- | --- | --- | --- |
| Initial public extract (`3e65dae`) | Earlier long-form protocol; Luna-max whole-work and Sol-medium local subset | Author-original was numerically higher, `78.0767` vs `74.1946`, but states were `INELIGIBLE`/`UNRESOLVED`. | Historical diagnostic only; not a valid preference result. |
| CWR `1.1.0` comparison (`61bc33a`, expanded at `24df6c7`) | Sol-medium binary judging; complete whole-work passes, then full chapter-local expansion | Both became `VALID`; author-original led `78.9174` to `74.0536`. | Protocol-scoped result retained in Git history. |
| Current six-chapter comparison (`e2fc09b`) | HBQ-RS `1.0.0`; Sol high; complete current WIP protocol | Direction reversed: GPT-5.6 Pro rewrite `83.4127`, author-original `75.5214`. | Results are comparable only within this protocol; five authorized excerpts are public and the remaining manuscript is private. |
| Figurative QPC1 (`8970e09`) | HBQ-RS 1.2/content-treatment era; seven one-leaf requests | 105/105 `YES`; no separation. | The isolated prompt/scope treatment was insufficient and authorized no rubric change. |
| Full-rubric QPC24 V5 (`3e840f3`) | Six complete 221-leaf passes at exact CWR head `4ce1204` | Strong public-control separation, but only four stable author-original/GPT-5.6 Pro rewrite differences. | Bounded discrimination evidence; no wording or weight promotion. |
| Full-book V7/V8/V9 (`0110cc6`) | HBQ-RS `1.2.1`; CWR runtime `1.2.3`; full declared coverage of the work-in-progress manuscript | Author-original `63.0202`; GPT-5.6 Pro rewrite `73.2369`; difference `+10.2167`. | Strongest current execution-and-coverage evidence for this artifact pair, not a comparative inference beyond its WIP protocol. Bounds are non-statistical, with 8 units / 1,817 positions versus 7 / 1,589. V8 remains archived incomplete; V9 is a zero-call deterministic correction, not a new run. |

Public Gray Blood material is limited to aggregate reports and the five
owner-authorized excerpts in the
[six-chapter package](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/gray-blood-ch1-6). Authorship must
remain explicit: **author-original** and **GPT-5.6 Pro rewrite**.

## Evidence map

### Flagship evidence

- [Established-rubric repeatability v4](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/the-part-that-arrives-first-repeatability/established-v4)
- [Fresh88 primary analysis](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-v3-fresh88-analysis-v1) and [overlap views](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-v3-fresh88-overlap-analysis-v1)
- [Gray Blood six-chapter comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/gray-blood-ch1-6)
- [QPC24 full-rubric confirmation](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-qpc24-two-pass-product-confirmation-v5-public-result-v1)
- [QPC24 V9 full-book aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-gray-blood-full-book-qpc24-rebaseline-v9-public-result-v1)

### Negative and diagnostic evidence

- [QPC1 figurative-treatment aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-qpc1-figurative-treatment-v1)
- [Paired-polarity analysis](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-hanna-polarity-paired-analysis-v1)
- [Four-state polarity/confidence decision](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-four-state-polarity-confidence-v1)
- [Confidence diagnostics](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-confidence-diagnostics-v1)
- [AI-writer preface analysis](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-ai-writer-preface-v1-analysis-v1)
- [Balanced DSPy held-out evaluation](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v4-balanced-dspy-heldout-eval-v1) and [versioned executor](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v4-balanced-dspy-heldout-exec-v1)
- [Full-leaf structural audit](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-full-leaf-structural-audit-v1) and [first-remedy portfolio](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-first-remedy-portfolio-v1)

### Guides

- [HBQ-RS standard](HBQ_RS_STANDARD.md)
- [Judging and score semantics](judging.md)
- [Benchmarking and confidence](benchmarking.md)
- [Leaf decomposition policy](LEAF_DECOMPOSITION_POLICY.md)
- [Validation and repair journey](VALIDATION_AND_REPAIR_JOURNEY.md)

## What remains genuinely unproven

- Full-rubric human alignment beyond the weak Fresh88 generated-only result. Bounded prompt-level confirmation exists, but no fresh or live human judging was performed.
- Reader outcomes, revision usefulness across representative projects, or a general literary-quality ranking.
- Superiority over established rubrics, other graders, or simpler controls on a held-out multi-story portfolio.
- Generalization of the Gray Blood author-original/GPT-5.6 Pro rewrite difference beyond that private WIP pair and its declared scope.
- A rubric promotion from the full-book result; V9 changed no wording, weight, criterion owner, or bundle influence.
- General figurative discrimination from QPC1, or universal validity of the content-treatment module.
- A universal batch-size recommendation; observed batch effects remain stack- and protocol-specific.
- Confidence-weighted scoring, low-confidence auto-resampling, or paired-polarity averaging as production defaults.
- Empirical resolution of every structural-audit candidate; the audit is not a defect backlog.

For the longer account of why negative evidence changed the product, see the
[validation and repair journey](VALIDATION_AND_REPAIR_JOURNEY.md).

## V16 comparative HANNA TRAIN measurement

The [V16 aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v16-comparative-train-v1/result.json)
records a useful but bounded direction: on 50 stories in five selected TRAIN
groups, scoring each ten-story prompt group in shared context twice in opposite
orders raised the HANNA-compatible drop-undefined six-axis
prompt-macro tied Spearman from `0.205269` to `0.337593` for Grok and from
`0.249094` to `0.329532` for Sol when the two comparison orders are averaged.
Mean six-axis MAE also fell from `1.121111` to `0.765333` for Grok and from
`0.993333` to `0.814722` for Sol. Independent raw-receipt arithmetic matched
both endpoint reports with zero mismatches. The direct strict all-five-prompt
result is undefined: retained prompt counts by axis were `5/5/5/1/4/5` for
Grok and `5/5/5/3/5/5` for Sol, while the mean comparative result retained all
five prompts on all six axes. That coverage difference limits the comparison.

The result is endpoint-separated, development-only, and not a full HANNA
comparison. It does not isolate comparison/batching/decimal/token effects:
comparative cells use two judgements per story and larger shared context, the
direct cells are historical rather than contemporaneous, and forward versus
reverse order still differs. Grok requested `grok-4.6` and reported
`grok-4.6-build`; Sol locally resolved requested `gpt-5.6-sol` at `high`.
Tools/subagents/web were disabled. Native contact cardinality remains unproven,
and Sol/provider reasoning attestation is absent; the independent check proves
receipt arithmetic, not those identities. It opens no confirmation,
generalization, selection, promotion, runtime, or endpoint-pooling claim. See the separate
[Grok](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v16-comparative-train-v1/GROK_TRAIN.md)
and [Sol](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-human-alignment-optimizer-v16-comparative-train-v1/SOL_TRAIN.md)
summaries.

## V17 standalone Sol replication

The [Sol result](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/e1c6f3bd0d34325ff4806cad8d49afaa340c49ca/evaluation-results/hbq-human-alignment-optimizer-v17-comparative-train-replication-native-v1/sol-result.json)
independently replays 48 fresh cells plus 12 pinned V15 measurements across 50
stories and five additional TRAIN groups. The primary mean-of-both-orders
Spearman is `0.423961`, with all five groups retained on every axis; mean
six-axis MAE is `0.784167`. The direct arm's descriptive macro is `0.417514`,
but Surprise retains only three groups, leaving its strict-five macro
undefined. This does not establish a clean comparative-method gain or
full-HANNA competitiveness.

The [Grok settlement](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/e1c6f3bd0d34325ff4806cad8d49afaa340c49ca/evaluation-results/hbq-human-alignment-optimizer-v17-comparative-train-replication-native-v1/grok-incomplete.json)
retains 23 response-backed cells and 25 terminal failures after a native quota
exhaustion observation. It is ineligible for subset metrics or an endpoint
performance comparison. Sol is a standalone TRAIN diagnostic, with no
confirmation, generalization, canonical full-HBQ, or runtime-promotion claim.

## WPB terminal collection

The later [WPB Grok settlement](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/87ae86b1cde49177b43d5791483421888f2d5ec6/evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/grok-incomplete.json)
records the historical 89 successful cells, one ambiguous terminal cell, and 39
unstarted cells. The original campaign remains terminal, and the owner
separately [authorized recovery](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/recovery-authorization-v1.json)
while preserving that evidence. The [2026-09-10 checkpoint](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/collection-progress-20260910-v2.json)
recognizes 127 native cells plus two owner-adopted local-session recoveries:
**129/129**. The v5 runtime resolved the earlier precontact size failure and collected
26 native results. Cell `0918` retains a documented source-equivalent generated-cache
provenance exception; later `-B` launches preserved the clean source package.
The [local schema-recovery proposal](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/schema-recovery-proposal-v1.md)
and [adopted projection](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/schema-recovery-adoption-v1.json)
account for recovered cell `0843`, whose native CLI-envelope binding remains
missing. Collection subsequently stopped at `1088` on a structured-output
validation failure. Its retained answer exceeds one evidence-note length limit
by one character. A separately reviewed projection preserves every score,
winner and coverage value; the owner has [adopted that projection](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/schema-recovery-1088-adoption-v1.json)
without another model call. All eleven later cells completed native admission and
replay. There is no confirmed
billing/quota failure. The original evidence remains preserved. Automatic
resends, subset alignment metrics, and incomplete-campaign fits remain prohibited.
The [complete mixed selection freeze](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/grok-selection-summary-v1.json)
was recorded at `2026-09-10T16:45:43Z`, after full input replay, the fixed 128-trial
TRAIN fit, and a second input-stability check. Independent replay reproduced the
same measurements and complete fit.
The selected profile agrees with the preferred answer on 70/105 TRAIN pairs
(66.7%) and 10/24 DEV pairs (41.7%). DEV had 13 losses and one tie. Equal
multipliers won 9/24 DEV pairs (37.5%). DEV selected between these two profiles,
so the one-pair difference does not establish independent generalization. The
historical summary retains `sol_validation_completed: false`; its predecessor
status and all earlier stopped attempts remain immutable. The later [matched Sol
completion](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-wpb-sol-completed-result-v1/README.md)
settles the full 129-cell Sol stage: 125 new measurements plus the four
preserved completions, with the frozen Grok choice unchanged. Sol records 61
wins/39 losses/5 ties over 105 TRAIN pairs and 11 wins/10 losses/3 ties over 24
DEV pairs. The report is development-screening-only, keeps confirmation closed,
and makes no native-admission, promotion, full-HBQ, identity, reasoning, or
provider-contact-cardinality claim. Its `provider_calls_made: 0` value applies
only to offline report replay; it is not a collection contact count.

The current broker companion and strict-schema successor passed their bounded
reviews. The [September 12 partial checkpoint](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/sol-partial-checkpoint-20260912-v1.json)
and both preserved local results remain predecessor provenance; no contacted
cell was resent. This coarse family comparison is not a full-HBQ alignment
result.

## Dryad source and full-HBQ preparation

The [Dryad source audit](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/87ae86b1cde49177b43d5791483421888f2d5ec6/evaluation-results/hbq-human-alignment-dryad-source-audit-v1/README.md)
reconciles 293 stories and 3,519 blinded evaluations from 600 evaluators. The
[frozen analysis protocol and implementation](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/87ae86b1cde49177b43d5791483421888f2d5ec6/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/README.md)
originally used 176 TRAIN and 60 DEV stories; rating outcomes for the 57 confirmation
stories remain excluded from the reported development comparisons. The pilot source
freeze computed their human targets in program memory before partitioning, and
freeze verification reads the confirmation subset. Whether the targets or corpus
summaries were seen by people or models, or influenced selection, has not been
established. This history must be considered before using the partition for a new
confirmation claim.
The [100-story budget amendment](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/baseline-budget-amendment-100-v1.json)
selects the first 70 TRAIN and 30 DEV stories in that frozen order, retaining all
178 criteria and identical endpoint payloads. It requires 2,300 baseline requests
per endpoint and preserves earlier evidence classes. The amendment followed
partial model observation; it does not retroactively satisfy the original study.
Source-defined novelty and usefulness are separate co-primary targets, with
all twelve raw axes also reported separately. There is no invented twelve-axis
human composite or sampled-leaf substitute for the full 178-question rubric.

The [September 12 Grok recovery checkpoint](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/runtime-data-recovery-checkpoint-20260912-v1.json)
verifies 279 logical requests and 2,160 verdicts: 277 native results plus the
local recoveries for 70 and 254. Request 266's separately authorized first contact
passed replay. Request 279 completed its provider contact before a historical
schema-path mismatch interrupted normalization. Its retained native response
passed independent offline recovery using the original schema bytes; no new
contact or response edit occurred. The current schema and original ambiguous
terminal remain preserved. This check replays 17 recent native results and
verifies 259 earlier identity commitments; it does not claim a fresh full replay
of that earlier prefix. Exactly 2,021 requests remain.
The [complete Sol collection](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/collection-progress-20260910-v3.json)
contains all 2,300 requests and 17,800 verdicts, including 26 complete messages
with unknown process exits. Stories 19 and 42 remain below the fixed 0.88 coverage
floor (0.8607 and 0.8648); no story filtering or coverage waiver was applied.
Grok fitting and comparison remain incomplete.

The earlier [selected-100 collection snapshot](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/collection-progress-20260910-v1.json)
independently replays 1,857 Sol requests and 14,376 verdicts. Ten connection-failed
requests have no saved answer; one replacement attempt per failed request is
owner-authorized, with 433 further requests untouched at that snapshot. The
selected 70/30 analysis path passed 53 focused tests and independent source
review, including complete synthetic optimization and comparison. No empirical
alignment fit or comparison has been produced, and the preserved coverage
rejections remain in force.

All [ten authorized replacements subsequently passed independent replay](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/selected100-recovery-native-checkpoint-v1.json),
adding 74 verdicts and establishing at least 1,867 recognized requests and 14,450
verdicts. Collection then entered the 433 previously untouched requests. The
original failures and their uncertainty remain preserved.

The [subsequent stopped-and-reconciled snapshot](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/collection-progress-20260910-v2.json)
recognizes 2,068 requests and 16,010 verdicts, leaving 232 requests untouched.
Seven complete, unchanged final messages passed native evidence checks without
new model calls. Their process exits remain unknown, bringing that separately
classified collection category to 17 answers. Neither these recoveries nor
the remaining collection can clear the preserved story-level coverage failures.

The provider-free qualification plan covers 18 passes and 261 requests.
Governed cohort execution, complete native replay, the fixed 128-trial TRAIN
optimizer, and conditional DEV comparison are implemented and locally tested.
The [first live qualification attempt](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/0b3437b022d4ed41418483ccab08eaca71c6cc08/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/qualification-attempt-1.json)
is terminal and invalid: six contacts produced five accepted HBQ checkpoints
and one response with an unexpected `question_id` of `pending`. Request 7
never started; 255 requests remain unstarted. All evidence is preserved, with
no automatic resend or subset metrics. Fresh alignment measurement and
unchanged-payload Sol validation remain pending. The empirical batch cap is
unset; synthetic tests and prepared targets establish neither alignment nor
generalization.

The separately frozen [v2 attempt](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/868355f316a1b6fb559a3e365613a6d3ea8748c0/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/qualification-attempt-2.json)
constrained each batch's response IDs and retained the original stories,
questions and prompt bytes. It produced 27 accepted checkpoints, including
one complete 178-question pass whose 23 native identities replayed successfully.
Contact 28 then returned an ambiguous post-launch transport outcome with no
native receipt or recoverable completed result. The run is quarantined,
with 233 requests unstarted and no cap, alignment result, subset metrics or
automatic resend. The structured failure does not establish a quota, billing
or timeout cause.

The subsequent [fixed-batch-eight baseline](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/72b18f0afdfc515a5b492c9afcb314bcd0af20b6/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/baseline-measurement-v1.json)
retains all 236 TRAIN/DEV stories and 178 criteria: 5,428 logical requests per
endpoint. Eight is an operating setting, not a qualified empirical batch cap.
As of 2026-09-08 UTC, independent prefix verification admits 80 requests and
622 verdicts: 79 admitted native requests plus one owner-adopted [study recovery
for request 70](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/grok70-quote-repair-adoption-v1.json).
Cohort eight is settled. Its recovered request lacks native CLI-envelope/request-ID
binding. The [contact-51 recovery](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/baseline-contact-51-recovery-v1.json),
request-70 adoption, original 51/70 attempts, and prior 69 commitments remain
preserved as historical evidence. The full baseline is incomplete; the owner's
standing continuation authority remains, but this admission record does not
authorize a next cohort by itself. At that snapshot, request 81 had not started;
terminal contacted records are not automatically resent.

The [subsequent v5 canary](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/selected100-grok-v5-canary-v1.json)
completed request 81 and passed native replay against all 79 protected native
identities. Its eight verdicts bring the recognized prefix to 81 requests and
630 verdicts, with adopted request 70 still separately classified. Reviewed
ten-request waves have started for the selected 100-story schedule. This is
collection evidence; no full-study admission or alignment result is claimed.

The [next checkpoint](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/collection-progress-20260910-v3.json)
records the first wave's stop at request 88, an unknown post-launch wrapper
failure with no retained complete answer. Nine completed peers passed individual
native replay, bringing recognized Grok collection to 90 requests and 702
verdicts; the full wave is not admitted. The owner subsequently
[approved one unchanged-payload replacement for 88](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/grok88-replacement-adoption-v1.json);
its original unknown outcome remains preserved. Sol collection separately reached
all 100 selected stories, 2,300 requests and 17,800 verdicts and passed complete
collection replay. It preserves 26 unknown-process-exit completions and all
earlier transport/replacement deviations. Stories 19 and 42 still fail the
unchanged coverage floor; full-study admission and comparative analysis remain
blocked.

The [replacement checkpoint](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/collection-progress-20260910-v4.json)
records one new request-88 attempt with its exact original prompt and schema.
It passed native replay, bringing Grok to 91 recognized requests, 710 verdicts
and 90 native identities plus the separate request-70 recovery. The original
failed attempt remains unchanged. The remaining 2,209 requests begin at 92;
this checkpoint grants no full-study admission or alignment result.

The [post-WPB continuation checkpoint](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/collection-progress-20260910-v5.json)
adds seven native ten-request waves, each followed by source-bound replay. Grok
has 161 recognized requests, 1,246 criterion verdicts and 160 distinct native
identities plus the separate request-70 recovery. The remaining 2,139 requests
are outside this completed prefix; later in-flight work is not counted. The
checkpoint retains every wave replay hash and the renewed route/controller
bindings. Full collection, coverage admission and analysis remain open.

The [next stopped-and-reconciled checkpoint](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/collection-progress-20260910-v6.json)
records 208 recognized requests, 1,610 verdicts and 207 distinct native identities
plus request 70. Eleven full waves after WPB passed replay. In wave 202–211,
seven peers passed individual replay; requests 203, 205 and 211 ended with unknown
wrapper failures, no retained complete answer and no trusted provider status.
The shared gate revoked and the supervisor stopped without resending. That
failed wave is not admitted. The three preserved failures and 2,089 untouched
requests await the new source-bound continuation; no billing/quota cause is established.

The [sequencing amendment](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/e367e2ea7a26aafb848a8f26471240db070a0b74/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/sol-sequencing-amendment-proposal-v1.md)
was [approved by the owner](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/sol-sequencing-amendment-v1.json)
after partial Sol observation. It preserves the first 120 requests, which remain
ineligible under the original ordering rule, and requires a Grok TRAIN winner and
DEV freeze before comparative analysis. As of 2026-09-08 UTC, Sol has 400 requests,
3,098 verdicts, and 400 unique threads. Only ordinal 221 uses the
[owner-adopted recovered transport](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/sol-recovered-transport-adoption-v1.json);
native endpoint contact cardinality and internal retry cardinality remain unproven.
Independent admission covers requests 1–400; later collection is outside this
checkpoint. These are incomplete collection counts, not alignment metrics or
complete-study admission.

Recovery-aware Grok TRAIN/DEV analysis and the original-sequence Sol comparison
are [implemented and locally tested](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/72b18f0afdfc515a5b492c9afcb314bcd0af20b6/evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/README.md).
They do not establish a complete Dryad baseline, fitted improvement, Sol
validation, alignment, selection, promotion, or release claim.

A later [selected-82 development aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-dryad-selected82-development-v1/)
summarizes a private continuation that completed provider-free frozen
70-TRAIN/12-DEV analysis and unchanged-fit Sol validation, retaining the
original 100-story collection and exactly 18 owner-excluded low-coverage DEV
stories. On the 12 selected DEV stories, the Grok novelty/usefulness Spearman
values moved from `0.5245`/`0.4266` at baseline to `0.6224`/`0.5524` for the
fitted candidate; Sol moved from `0.4476`/`0.3636` to `0.5664`/`0.5804`.
However, each prespecified 2,000-replicate paired-bootstrap lower bound for
mean co-primary gain was exactly `0`, below the strict-positive requirement.
Neither endpoint retained the candidate. This is a filtered, private
development analysis, not full-100 admission, independent confirmation,
canonical weight promotion, or a release result. The local aggregate reports
are SHA-256 `b36b62a4438a80631b482e92c466d223a408078e60c0aeb86a978a7f97a37821`
(Grok DEV) and `f7ad92f19153ac241da8b1d6c9bdea680281c2e80c059b628623cbb33a8cdb29`
(Sol validation).
On those same 12 identities, descriptive score-range checks found one Grok
score at or below `10` and none at or above `90` for either profile; Sol had
none at or below `10` and one at or above `90` for either profile. Mean absolute
Grok–Sol score difference moved from `20.38` at baseline to `22.15` for the
candidate (maximum `30.70` to `26.75`). These are endpoint-comparison and
extreme-score counts, not repeated-judgment reliability or evidence that the
candidate generalizes. The public aggregate package was redaction-audited
on 2026-10-01 against its three pinned private source-report hashes; no
underlying story or individual reader ratings were added to this repo.
One historical-runtime integration test remains red:
`test_public_fit_binds_real_source_verified_runtime_before_inputs` expects
`schema/hbq_judge_response.schema.json` SHA-256
`49c7d824ba5dd957e67968ba3ae6ceb8a7ed9434dfb0dfc654836a76613c7854`
from the frozen `protocol-v2.json`, while the unchanged tracked current file
is `8896aabcd8f8a503f171d95d70117535da22ceff90400ff8698ee8b3f607edd8`.
The selected-82 aggregate is not exact-current-revision runtime acceptance;
the old pin and present schema must not be silently rewritten to make it green.

## TTCW creative-writing expert comparison — baseline retained

The [aggregate-only development result](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/3003c8db3cd54124b9125d915156019c99cf833e/evaluation-results/hbq-human-alignment-ttcw-expert-v1/)
uses the exact author-released TTCW annotations for 36 AI stories in twelve
matched plot groups. Unlike Dryad's regular readers, these are
creative-writing expert judgments. The baseline story-level expert-target
Spearman was `0.7479` on Grok and `0.6956` on Sol; frozen trial-15 weights
lowered them to `0.6904` and `0.6236`. Within-plot concordance was `0.8333`
for both profiles on both endpoints. Both paired-bootstrap gain bounds were
negative. The candidate failed its prespecified two-endpoint gate and is not
retained. The source-admitted private comparison, independent saved-session
replay, and pretarget prediction evidence remain outside this repository by
exact hashes in the linked package. No individual ratings or story text are
published here. Its private comparison and label-admission report hashes were
verified on 2026-10-01; the redaction-audited aggregate is public, but no
runtime change, rubric promotion, or product release follows from it.
