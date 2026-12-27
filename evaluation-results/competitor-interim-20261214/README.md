# CWR competitor comparisons: interim, 14 December 2026

**[Japanese haiku: beauty](../haiku-beauty-v1/README.md).**
Across 90 within-block pairs on 20 development poems, novice means
earned .811 against expert means versus .444 for ink count and .600
for ink width. Splitting the experts into disjoint halves preserved
70 strict orders, reversed ten and tied on one side ten times. Novice
halves preserved 68, reversed 16 and tied on one side six times.
No full-panel mean hit either endpoint. This is inter-reader agreement,
not CWR grading, repeated judgments or imagery vividness.

**[Voice under a changed original](../hbq-voice-crossover-v1/README.md).**
Voice followed both originals in 6/6 constructed families versus 4/6
for character trigrams and 2/6 for overall editing. Both length and word
overlap tied throughout. Voice repeated 24/24 choices and switched edits
with the source 24/24 times; overall repeated 22/24 but switched only
10/24 times. The 48/48 voice matches measure pattern following, not
quality discrimination or reader preference. Advance for testing only.

**[Voice preservation](../hbq-voice-preservation-v1/README.md).**
Both prompts ranked 10/12 synthetic contrasts as intended twice. General
repeated 24/24 verdicts but only 16/24 cue choices. Contrast repeated
23 and 18 respectively. Both missed the sink poem. Closest length alone
got 11 right with one tie. Do not advance the detailed instruction.

**[Do readers agree on when to switch?](../literary-style-reader-agreement-v1/README.md#do-other-readers-switch-the-same-way)**
On 323 matched reader-switch comparisons with positions fixed, net
agreement was .136 for another reader, .093 for trigrams and .074
for cadence. When positions changed too, always picking first earned
.172. Keep that condition separate. Neither measures repeat grading.

**[When readers change their style choice](../literary-style-reader-agreement-v1/README.md#does-a-different-reference-change-the-same-readers-choice).**
Holding both candidates and order fixed, cadence matched .545 of
individual choices versus .511 for trigrams. On 177 reader switches
after a new reference, cadence followed 39 and opposed 28, versus
41 and 22 for trigrams. This is reference sensitivity, not repeatability.

**[Similar style across novel excerpts](../literary-style-reader-agreement-v1/README.md#can-cadence-distinguish-the-closer-style).**
On 1,680 triplets, cadence matched individual choices at .541 versus
.531 for trigrams and .531 for first position. Removing line breaks
reversed 256 decisions. Closest length earned .487 but got 11 of 12
invented voice contrasts right and tied once. No repeat judgments or
human revision preferences in this comparison.

**[PsychDepth and Dryad: does applicability improve ranking?](../psychdepth-strategy-20261223/DECISION.md)**
Dividing the same YES counts by assessed questions instead of twelve
changed agreement by −.008 on PsychDepth, +.007 on Dryad writing and
+.014 on enjoyment. All three paired ranges include losses. No matched
repeat grades; three separate P2 stories kept every order despite
larger score drift for pooled answers than for full CWR.

**[Evidence 577–741 words apart](../hbq-knowledge-distance-v1/README.md).**
General and linked instructions each got all 12 conditions right on
both readings in both orders. Both preserved all eight dated contrasts
without ties or reversals. No advantage for linked when both prompts
had to cite two passages. Two invented stories, no human outcomes.

**How much do the missed comparisons matter?** In each of the two
shorter studies, general got all seven complete dated pairs right
twice. One correct reading and one abstention on the eighth pair
limit the stable margin over all eight to [.875, 1]. Linked achieved
1 on all eight. In the longer stories both achieved 1 with no gaps.
These [limits](timing-bounds.json) describe possible completions,
not sampling uncertainty. Run [timing_bounds.py](timing_bounds.py)
with CWR 1.4.21 in the source tree. Uncertain timing cases are excluded:
abstaining there is correct.

**[Can saved judgments recover the imagery grade?](../hbq-poetry-image-components-20261223/README.md#can-direct-vividness-and-two-verdicts-recover-the-graded-reading)**
Direct vividness plus concrete and interaction verdicts could reproduce
at most 54/82 actual grades. Limiting rounded vividness on negative
verdicts changed 0/172 scores. The shortcut had no endpoint hits but
tied 377 reader pairs twice versus 227 for actual grades. Its stable
reader margin was .244 versus .257, an uncertain difference.

**[Independent imagery evidence](../hbq-graded-imagery-41-20261223/SOURCES.md).**
Mehl and colleagues' workbook supports shared-reader comparisons within
genres but lacks verified stimulus links here. POEMetric's released poems
do not establish item-level expert ratings. Neither is counted as a new panel.

**[Unexpected wording and reader imagery](../hbq-graded-imagery-41-20261223/README.md#does-unexpected-wording-help-readers-picture-a-poem).**
Breaking graded ties by word surprise lowered credit from .644 → .640
to .615 → .626 over two readings. It forced all 779 strict reader pairs
apart and raised reversals from 7 to 113. Length earned .702 → .685.
Both tie-breakers reuse fixed scores; neither supplies a new judgment.

**[Competing witnesses and missing evidence](../hbq-knowledge-transfer-v1/README.md).**
Linked passed 12/12 synthetic conditions versus 9/12 for general.
Both correctly abstained on all missing scenes. Accepting an extra
citation narrowed the gap to one verdict. Linked repeated 24/24
verdicts and general 23/24, preserving 8/8 versus 7/8 known timing
contrasts twice. No matched ties or reversals; one missing rank.

**[Knowing a fact before learning it](../hbq-knowledge-order-v1/README.md).**
The linked prompt passed all 12 synthetic timing conditions across two
orders and two readings; general passed 11. Both cited the intended
fragments every time. One extra abstention explains the entire gap.
Neither test establishes long-work performance or human alignment.

**[Repairs that leave another error](../hbq-nonfiction-repair-v1/README.md).**
The fraction of faithful lines and direct 1–7 ratings each recognized
8/8 partial repairs twice. Whole-passage verdicts tied on all eight.
The line check found each error but did not beat direct. Synthetic
transpositions only, no human ratings.

**[Scripts and creative nonfiction](../hbq-script-nonfiction-v1/README.md).**
On synthetic script edits all three methods passed 8/8 pairs twice.
On nonfiction the extra audit instruction passed 3/8 versus 4/8 for
registry and direct. It repeated all target answers but scored 12/16
texts at the floor. Several unchanged passages made unsupported claims,
so whole-text rejection could be justified. Neither form supports
advancing the instruction. No human or performed-audio evaluation.

**TTCW expert rankings.** On [22 pairs sharing a plot](../hbq-ttcw-generator-lexical-20261216/README.md#can-a-generator-comparison-match-the-expert-ordering-without-the-story),
CWR and vocabulary diversity each matched 20 expert orders. So did
generator identity plus expert scores on other shared plots, without
reading the target stories. Vocabulary diversity matched that baseline
on every pair; CWR repaired two mistakes and introduced two. Only 28/36
stories had all five judges and no matched repeat panel was available.

**Expert and nonexpert excerpt preferences.** On [eight selected MFA
pairs out of 145](../hbq-mfa-selected-preference-development-v1/README.md#did-cwr-beat-simple-text-baselines),
equal-pair expert credit was .625 for CWR versus .417 for length and
.417 for vocabulary diversity. Nonexpert credit was .508, .664 and
.456 respectively. Omitting one target author could erase the length
gap on either panel. One of 14 CWR scores reached the ceiling. No
matched repeat grades or independent confirmation.

On those same pairs, [one other voter](../hbq-mfa-selected-preference-development-v1/README.md#how-often-did-voters-agree-with-each-other)
agreed with an expert .583 of the time and with a nonexpert .638
within their respective panels. Both gaps versus CWR changed sign
when omitting a target author. Counting the focal expert's own vote
in the majority inflated agreement from .583 to .792. These are
between-voter comparisons, not repeat grades.

**[Comparing drafts across readings](../../docs/repeat_rank_diagnostic.md#what-if-the-drafts-were-graded-on-different-passes).**
On imagery, 18 confidence rankings that agreed on both passes could
reverse when comparing one poem's first score with another's repeat.
Eleven had agreed with readers and seven had disagreed. Another wrong
order could become a tie. For graded imagery, seven reader-ranked pairs
tied on each pass but either poem could win when mixing passes.

| Panel and method | Right / wrong twice | Right / wrong with all four score choices | Either can win | Can tie only against one direction | Always tied |
|---|---:|---:|---:|---:|---:|
| Imagery CWR | 65 / 12 | 65 / 12 | 0 | 38 | 703 |
| Imagery confidence | 429 / 260 | 418 / 252 | 117 | 5 | 0 |
| Graded imagery | 276 / 76 | 274 / 76 | 21 | 222 | 220 |
| Direct vividness | 386 / 152 | 386 / 152 | 0 | 61 | 193 |
| Story coherence CWR | 30 / 4 | 30 / 3 | 1 | 7 | 15 |
| Story confidence | 39 / 5 | 38 / 5 | 3 | 0 | 3 |
| Direct coherence | 38 / 6 | 38 / 6 | 1 | 3 | 0 |

The first two columns after method use 779 strict reader pairs in
[imagery](../hbq-graded-imagery-41-20261223/README.md) and 45 in
[coherence](../hbq-cohesentia-repeatability-20261215/README.md).
The last three include **all** 820 and 66 pairs respectively and omit
strictly separated scores. Never reversing is weak evidence when 703
pairs always tie. These are exact descriptive counts for two saved
readings, not new grades or independent estimates of future risk.
Run [cross_readings.py](cross_readings.py) with the same three roots
as [transitions.py](transitions.py). [All outcomes](cross-readings.json).

**[Communicating a metaphor](../metaphorical-connections-v1/README.md).**
On 109 poems under six prompts, 105 had an unambiguous success or
failure label. Recovering both prompt nouns from the remaining language
earned .545 versus .673 with nouns visible and .690 for simply counting
distinct prompt nouns. Removing the nouns reversed 71/304 orders.
This is context sensitivity, not repeated grading. No CWR or direct
judgment; four other prompts remain outside analysis.

On [57 pairs with identical counts of both nouns](../metaphorical-connections-v1/README.md#does-one-side-of-a-metaphor-help-recover-the-other),
supplying one noun to recover the other earned .468 versus .666 for
the original visible score. The cue directions disagreed on 24/57.
The new score got 15/19 right with at least one noun present but only
13/38 with neither. Do not use it to judge implicit connections.

**[Story coherence replay](../hbq-cohesentia-repeatability-20261215/README.md#could-unresolved-answers-close-the-gap-to-direct-ratings).**
All 24 CWR scores and 24 direct ratings matched. Six readings left
intentional difficulty unresolved. Across 324 distinct combinations of
reported scores and bounds, net stable agreement ranged from .578 to
.667 versus .711 for direct ratings on the same 45 strict reader pairs.
This sensitivity check adds no grading trials.

**[Can reweighting fix imagery?](../hbq-graded-imagery-41-20261223/README.md#could-any-weighting-of-the-verdicts-match-direct-vividness)**
On 779 reader comparisons even the best of all 4,683 rankings of the
six answer patterns reached only .564 → .576 credit and .118 net stable,
versus .644 → .661 and .300 for direct vividness. Combining both sets
of verdicts capped credit at .588. These are separate hindsight bounds,
not candidate results. They exclude confidence and the evidence text.

**[Poetry contract replay](../hbq-graded-imagery-41-20261223/README.md#do-the-original-readings-still-match-the-current-scoring-code).**
The current scorer at be4aaf9 reproduced all 82 saved six-question
reports, with matching prompts, schemas and 492 verdicts. All passed
strict import. The original two readings gave .068 net stable agreement
with readers versus .300 for direct vividness. The 703 persistent CWR
ties in 820 pairs remain a limitation. Replay adds no grading trials.

**[What adding image interaction changed](../hbq-graded-imagery-41-20261223/README.md#does-image-interaction-help-the-same-rankings-twice).**
Combining both imagery confidences earned .280 net stable agreement,
versus .178 concrete alone, .217 all six and .300 direct. Of 79 extra
net correct orders over concrete alone, 76 came from pairs that had
tied or reversed. Reversals rose from 26 to 57 across 820 pairs; 37/41
scores were near ceiling on each pass. No clear paired advantage.

**[Imagery resolution](../hbq-graded-imagery-41-20261223/README.md#which-reader-distinctions-are-missing-from-the-questions).**
On 422 poem pairs with identical CWR verdicts within both readings,
two disjoint groups of readers agreed on 322.4 pairs in expectation.
Net repeated alignment there was .370 direct, .330 graded, .267 confidence
and zero CWR. Length scored .564 there but −.260 where CWR distinguished
the poems at least once. These are exploratory splits of the same 51 readers.

**Sensory tie-breaking failed.** On [40 reader-rated poems](../hbq-graded-imagery-41-20261223/README.md#can-sensory-strength-break-ties-reliably),
ordering tied imagery grades by sensory strength removed every tie but
raised reversals from 7 to 89 of 779. Credit changed by +.019 then −.006.

**Using agreement to select imagery rankings.** [Two graded readings](../hbq-graded-imagery-41-20261223/README.md#is-a-second-reading-worth-it-for-choosing-rankings-to-show)
agreed strictly on 352/779 reader pairs, with .784 accuracy versus
.761 for the largest first-pass gaps at the same coverage. The gain
was uncertain (+.023 [−.069, .096]). CWR reached .844 by showing
only 77 pairs. No method clearly justified repeating solely to filter.

**Prospective imagery update.** On [40 of 41 reserved poems](../hbq-graded-imagery-41-20261223/README.md)
with reader means, graded imagery earned .6444 versus CWR .5205,
direct vividness .6438 and words .6393. Its gain over CWR was +.1239
[.026, .201]; it did not clearly beat either simple comparator. Direct
had lower mapped error. On the first reading graded
scores tied 304/779 pairs versus CWR's 665. No grade separated vivid
but inert imagery from active imagery at the two binary cutoffs.

When [only the same readers count on both poems](../hbq-control-imagery-transfer-v1/README.md#does-reader-matching-matter-on-the-previously-opened-poems),
23 of 780 reader orders reverse. Graded trails direct on both readings
(.641 vs .647 and .645 vs .663); both difference intervals include zero.

On [27 seven-word controls](../hbq-control-imagery-transfer-v1/README.md),
scoring sensory resolution separately earned .730 → .728 against shared
readers, above the combined criterion (.704 twice) but below direct
vividness (.754 → .743). Net stable was .448, .408 and .489 respectively.
No method hit its ceiling; resolution hit the floor 13/54 times versus
18/54 combined and 7/54 direct. Resolution had the lowest mapped error,
but missed the frozen ranking screen. These non-poetic texts share the
earlier study's reader pool; they do not independently confirm poetry results.

Against [51 individual readers](../hbq-graded-imagery-41-20261223/README.md#how-well-do-repeated-judgments-match-individual-readers)
on those same poems, direct vividness earned .574 → .581 versus graded
.568 → .569, CWR .514 → .519, confidence .559 → .549, words .560 and
the remaining panel .6535. [One other reader](../hbq-graded-imagery-41-20261223/README.md#one-other-reader-versus-a-panel)
earned .5525. On 86 pairs of identical word count, one peer earned
.537 [.507, .583]; all four model methods had intervals spanning .500
on both passes. CWR tied twice on 22,004/26,014 full-panel strict reader–pair
slots. Graded's advantage over CWR in repeated correct minus repeated
wrong orders was uncertain (+.080 [−.024, .183], equal reader weights).

In [eight synthetic image swaps](../hbq-imagery-swap-v1/README.md),
the old criterion gave 3/4 throughout. A separate contribution score
favored the intended context for only one of four fixed lines and
called none of the crossed images minor. Vividness was at ceiling
8/8. Both arms completed; no reader ratings or repeat grades. The
split failed its diagnostic and is not a replacement score.

Requiring [a specific link from image to inference](../hbq-imagery-bridge-v1/README.md)
preserved the intended contribution ranking on 3/4 fresh lines versus
2/4 for removal alone. The rest tied twice. Both prompts hit the vividness
ceiling on 16/16 readings. The one extra distinction was about literal
evidence; no human reference or general advantage follows.

On [Reeve's labeled literary passages](../reeve-description-v1/README.md),
three visual words earned .522 on 1,102 equal-length pairs versus .510
for peak visual and .530 for general perceptual strength. Unrestricted
credit was .690 versus .693 for length. This passage-selection test
failed; it does not test word localization or repeated grading.

On [eight previously unscored Oz chapters](../vdl-visual-anchor-v1/README.md),
the highest visual-strength word located human-marked descriptions at
.719 versus .668 for general sensory strength, .602 for center position,
.542 for random selection and .488 for word length. The paired visual
advantage over general strength was +.0512 [.0010, .1003]. This frozen
test covers mixed sentences only (451 and 359 per annotator); it is
deterministic word selection, not a quality score or repeat grading.

On the same chapters, [selecting ten lines per chapter](../vdl-visual-anchor-v1/README.md#can-the-lookup-choose-which-lines-to-inspect)
by three visual words gave .613 joint highlight credit versus .494 for
length and .500 for sensory strength. Neither advantage was clear.
The selected lines recovered only .187 of jointly marked lines on average.

On [21 contexts with critic-selected images](../vild-image-localization-v1/README.md),
five-word sensory strength earned .555 author-weighted localization
credit versus .588 for single words and .565 for word length. Changing
the window from three to five words reversed 936/3,735 orders. A visual
word lookup placed its top hit in a marked passage at .725 versus .371
for random selection. This secondary result does not measure literary
effectiveness. No model repeats or reserve evaluation.

[Five-word quotes around a visual peak](../vild-image-localization-v1/README.md#does-a-visual-anchor-find-the-rest-of-the-image)
recovered .380 of marked words across all 22 development contexts.
Precision on the other four words was .600 versus .623 for random
anchors matched on hit or miss. The latter requires reference marks.

In [one Dutch story](../dutch-style-localization-v1/README.md), mean word
length ranked stylistically noteworthy spans at .633 across 818 strict
within-clip pairs and .726 on 287 where style and emotional intensity
favored opposite spans. Against individual listeners it earned .614;
other listeners earned .785. [Multilingual BERT surprise](../dutch-style-localization-v1/README.md#does-contextual-surprise-help)
earned .549 with eight words of context per side versus .487 in isolation.
It trailed length after every clip deletion. Four-word context earned
.550 but reversed 145/819 orders relative to eight. This measures text
context sensitivity against listener judgments after audio presentation.
Independent repeat grades are unavailable. No second-story evaluation.

On [143 English two-word metaphors](../two-word-aptness-v1/README.md),
human familiarity ranked contextual aptness at .771 and concreteness
at .520 across 10,004 strict pairs. Masked word predictability earned
.606 in the sentence and .557 alone. The difference between those
predictors earned .573, missing its .600 screen. On pairs favoring less
familiar expressions, its advantage over sentence prediction fell from
.108 to .026 [−.025, .067 across splits] when [different readers selected
and judged pairs](../two-word-aptness-v1/README.md#does-the-advantage-survive-a-change-of-readers). No repeat
grades or CWR comparison. Keep the remaining 157 expressions closed.

On [22 Italian literary metaphors](../literary-metaphor-context-v1/README.md),
four checks ranked reader-rated meaningfulness gains at .467 → .533
versus direct .493 → .463. They kept 3 correct and 16 wrong orders,
versus direct's 54 and 64. In context, 41/44 checklist scores and
43/44 direct scores hit ceiling. Three checks never varied. The lexical
repetition control (.621) relied on three passages by one author.
Compared with [assuming a maximum contextual rating](../literary-metaphor-context-v1/README.md#did-reading-the-passage-help-predict-gains),
reading the passage improved checklist credit twice on 3/227 pairs
and worsened it twice on 17. Direct improved none twice.
Do not advance the checklist. This target is meaning, not poetic quality.

With [the same object in each version](../hbq-imagery-feature-v1/README.md),
the feature check favored the intended detail on both readings in 4/4
contexts versus 1/4 for removal. Its role scores changed more often
(2/12 vs 1/12), and both arms gave all detailed lines maximum vividness.
The gain is limited to two constructed blocks with no reader reference.

On [two new poems](../hbq-imagery-increment-v1/README.md), the feature
prompt preserved all 12 intended distinctions twice. Asking only what
the line added reduced role ceilings from 4/8 on each pass to 1/8 then
0/8 but preserved 10/12. Both misses involved one ambiguous image.
Word count tied eight and missed four. No human reference or promotion.

**[Imagery evidence coverage](../hbq-graded-imagery-41-20261223/README.md#does-broader-evidence-predict-stronger-imagery).**
The two questions together cited every word on 26/38 poems then 25/38.
Ranking by cited share gave net stable agreement −.020 versus direct
.343. On 24 poems with both questions citing evidence twice, rewarding
distinct citations reversed 64 reader comparisons between passes and
was wrong twice on 144 of 275. Keep the quotations for diagnosis.

**[Tie-breaking on each pass](../hbq-graded-imagery-41-20261223/README.md#does-the-length-tie-break-repeat).**
Using length to break direct vividness ties raised net stable agreement
from .300 to .425 but introduced 20 reversals. Reusing length on pairs
tied both times accounted for 87 of 97 extra net correct orders. The
remaining gain was +.013 [−.013, .048]. Earlier panels were mixed.

**[Using both readings](../hbq-graded-imagery-41-20261223/README.md#can-repeated-readings-improve-on-word-count).**
Letting two agreeing direct ratings override word count earned .715
on 779 reader pairs but produced 33 circular preferences. Sorting by
mean direct score then length earned .711 without cycles, up .056
[.014, .094] over the mean alone. Its advantage over length alone was
uncertain (+.071 [−.065, .208]). Neither combined rule has repeat grades.

**[Same-judge repeat](../hbq-graded-imagery-41-20261223/README.md#second-reading).**
Direct kept 566/820 strict orders versus graded 359, CWR 79 and
confidence 720. Of 779 reader comparisons, direct was right/wrong twice
on 386/152 versus graded 276/76. Graded minus direct net stable credit
was −.044 [−.221, .120]. Graded also trailed on repeat credit (.640 vs
.661). Do not prioritize it over direct. CWR hit the ceiling on 39/41
repeats versus graded 8 and direct 0. Only graded hit the floor (once).

Even [optimally reassigning the scores](../hbq-graded-imagery-41-20261223/README.md#could-better-ordering-alone-fix-the-rating-errors)
to match reader order left CWR with mapped absolute error .303 → .313
and confidence .244 → .250 versus observed direct .129 → .120.
Better ranking alone cannot repair the level mismatch on these poems.

At two calls per score, [direct + graded](../hbq-graded-imagery-41-20261223/README.md#work-per-score)
took 11.24 summed turn seconds versus 7.74 for two direct ratings on
40 rated poems. The extra 3.50 s [2.99, 4.03] bought no clear reader
gain (+.0167 [−.0242, .0641]). Two direct ratings leave no independent
second average to compare repeatability.

On [480 reader pairs with identical CWR verdicts](../hbq-graded-imagery-41-20261223/README.md#which-new-rankings-survived-a-second-reading),
confidence got 261 right twice but 150 wrong twice and flipped 62.
Direct vividness got 235 right twice, 84 wrong twice and flipped none.
The other 185 CWR ties differed only in figurative applicability.
Neither reweighting identical verdicts nor treating applicability as
quality offers a supported fix.

At [two calls per poem](../hbq-graded-imagery-41-20261223/README.md#is-a-second-question-worth-a-second-call),
mixing direct and graded scores earned .671 versus .655 for averaging two
direct judgments (difference +.017 [−.024, .064]). The mix also had
higher mapped error. Compared with single direct judgments, it preserved
more strict orders (606 vs 566) but reversed 36 vs zero. These are
recombinations of saved grades; only one two-direct average is available.

These are **matched comparisons within each row**, not a combined leaderboard. Kyoto’s historical model rows match story identities, but their supplied text and context are not reliably identical to CWR’s; that exception is marked below. Higher is better for correlation and pair credit; lower is better for error. Δ is CWR minus the named comparator unless the row specifies another contrast. The panels, human populations, constructs and units differ. All are development results or exposure-qualified; none establishes independent confirmation or a release. Individual scores, reference ratings and stories are not reproduced here. Each linked source report describes its sample, methods and evidence limitations.

The [individual-reader extension](../hbq-poetry-confidence-reader-expansion-20261223/README.md) found a small, uncertain confidence advantage over direct vividness on 28 poems: +.0111 [−.0608, +.0835]. The [four-panel imagery comparison](../hbq-poetry-image-components-20261223/README.md) found a larger gain from separating imagery from other language criteria on 23 Chaudhuri poems, but the two imagery criteria together still trailed word count and direct vividness there.

[Limits of imagery reweighting](../hbq-poetry-image-components-20261223/README.md#can-reweighting-the-same-verdicts-catch-up): on all 25 Chaudhuri poems, even a hindsight ordering of six-question verdict patterns tops out at .6037, below words (.7107) and direct vividness (.7425). On the 28-poem expansion, 180 of 350 canonical ties have identical verdicts; reweighting cannot split them. Confidence adds information but also introduces errors. These are exposed samples without repeat grades; no scoring change follows.

On [47 same-strategy PsychDepth pairs](../psychdepth-strategy-20261223/README.md), CWR scored .506 against five readers, versus .621 for adapted PDS and .637 for word count. Across all 110 pairs, [matching the five dimension names](../psychdepth-strategy-20261223/README.md#do-the-dimension-labels-matter) added less than .003 credit for each PDS method versus mismatched labels. Even the other four readers showed no clear matching advantage. Composite agreement alone cannot validate separate diagnostics. These are retrospective comparisons on previously opened data; no scoring change follows.

When [four readers unanimously favored the shorter story](../psychdepth-strategy-20261223/README.md#when-four-readers-favor-the-shorter-story),
CWR agreed with the fifth reader at .260 versus adapted PDS .558
(31 slots from 15 pairs, equal represented premises). PDS minus CWR
was +.298 [.039, .583], but the interval crossed zero when retaining
the original slot weights. Across all pairs CWR picked the longer
story only 57/110 times. This is a selected failure pattern, not
evidence for a blanket length penalty.

For [relative empathy versus emotional impact](../psychdepth-strategy-20261223/README.md#can-a-score-identify-a-relative-strength),
CWR character versus effect earned .483 [.388, .560], adapted PDS
.520 and four other readers .441. Two disjoint reader panels reversed
each other 531 times versus 393 strict agreements in 1,650 overlapping
comparisons. This limits claims about specific strengths even when
the overall story order is correct.

On [12 pairs also within 10% in length](../psychdepth-strategy-20261223/README.md#matching-strategy-and-length-together),
balanced scored .725, full CWR .538 and words .438. At 20% (22 pairs),
the scores were .635, .500 and .504. Both balanced-minus-CWR ranges
included zero. These overlapping subsets lack matched repeat grades.

On [51 stories with each premise held out in turn](../psychdepth-strategy-20261223/README.md#can-the-focused-scores-predict-the-reader-scale),
pooling twelve answers reduced reader-scale MAE to .467 versus .535
for full CWR, .522 for the training mean, .500 for words and .468 for
adapted PDS. The advantage over PDS changed sign in deletion checks.
Pooled predictions tied 12/110 pairs, had no endpoint scores, and
lack matched repeat grades. Only the calibration fit was held out.

That lower error [did not carry over to Dryad without refitting](../psychdepth-strategy-20261223/README.md#does-the-calibration-transfer-without-refitting).
On 30/30 development stories, pooled versus full CWR error was
1.102 versus 1.059 for writing and 1.052 versus .862 for enjoyment
on a 1–9 scale. Both paired ranges included zero. Pooled tied 13/435
pairs versus none for full CWR. Neither reached a scale endpoint.
The separate three-story P2 repeat showed greater pooled drift.

PsychDepth's 110 within-prompt comparisons describe observed score
orders. Only one pair passed the stricter report comparison: the other
109 differed in applicability. Even with hindsight, [a fixed set of six
questions](../psychdepth-binary-envelope-applicability-v1/README.md#could-a-small-set-of-questions-explain-the-mismatches)
could cover every mismatch in at most 21 pairs including the original
match. All 51 reports recorded identity weight profiles; requiring
matching weight adjustments changed no decision.

On [127 two-word metaphors](../two-word-aptness-v1/README.md#does-sensory-detail-predict-aptness),
mean sensory strength ranked aptness at .483 and added sensory detail
at .492 versus sentence prediction at .598. Both paired gaps excluded
zero in favor of sentence prediction. Visual strength earned .608 on
concreteness but only .474 on aptness. No repeated judgments.

On [62 matched simile pairs](../hauser-simile-quality-v1/README.md#do-good-comparisons-evoke-the-same-senses-as-the-source),
matching the literal sentence's sensory profile earned .412, behind
mean sensory strength of new words (.650) and HAUSER Quality (.602).
Strength's lead over Quality was uncertain: +.048 [−.158, .259].

The [masked-word source-fit test](../hauser-simile-quality-v1/README.md#does-the-literal-sentence-help-predict-a-good-comparison)
failed its development screen: .467 [.312, .627], with 15/74 orders
reversing when the comparison sentence changed. No repeat grades or
reserve evaluation.

On [70 simile pairs with added words](../hauser-simile-quality-v1/README.md#can-one-word-carry-the-comparison),
taking the strongest source-supported word instead of averaging earned
.505 versus .464. It corrected five orders and broke six; the positive
source-weighted gap was uncertain. Mean surprise led at .660 (direction
selected post hoc). No independent repeats or reserve use.

On [73 generated similes from 21 source sentences](../hauser-simile-quality-v1/README.md),
HAUSER Quality earned .542 within-source credit versus BERTScore large
.538 and word count .498. Quality minus BERTScore was +.004 [−.179,
+.197] on 74 strict pairs; 27 human ties were excluded. Neither main
method tied. This new comparator panel has no CWR scores or independent
repeat grades. A separate 75 candidates remain reserved.

On [HANNA Fresh88](../hanna-fresh88-order-v1/README.md), historical
descendant 13 reduced mean absolute error on both judges. On the 16/19
fully covered stories it changed dimension ordering credit from .435
to .440 on Grok and .734 to .581 on Sol. Across all 102 dimension
comparisons, judge reversals fell from 15 to 4 but single ties rose
from 44 to 60. No same-judge repeat. This compares historical prompts,
not current full CWR. [All 19 stories matched the earlier development
archive](../hanna-fresh88-order-v1/README.md#did-the-child-get-better-at-matching-scores-to-stories)
despite different item IDs. The historical HBQ mapping earned .400
dimension credit versus .723 for length. Fixed 3 had lower MAE (.795)
than either direct prompt or the mapping; it ties every pair.

On [80 generated Fresh88 stories](../hanna-fresh88-order-v1/README.md#when-two-full-rubric-judges-agree-are-they-right),
the historical full-rubric judges agreed strictly on 37/67 within-prompt
pairs but were both right on only 9 and wrong on 28. Equal-prompt credit
was .451 on Grok and .495 on Sol; 47/80 and 17/80 scores hit zero.
All 64 zeros followed [deductions larger than positive base scores](../hanna-fresh88-order-v1/README.md#why-did-64-scores-hit-zero).
Proportional deductions removed every zero but raised both shared
successes and shared mistakes by nine. Both judges marked 77/80 stories
short of closure. [The historical penalty prompts](../hanna-fresh88-order-v1/README.md#did-the-judges-receive-the-completion-declaration)
lacked the structured completion field now supplied on fresh task-contract
runs. Removing the disclosure question alone erased no deductions.
Net joint agreement on the
recorded scores was −.284 per pair versus −.088
[−.303, .142] per prompt. This is inter-judge evidence only.

## At a glance

### Human alignment, repeatability and saturation

In an [original-only review of 31 suggestions](../hbq-revision-triage-v1/README.md),
direct advice repeated 31/31 times and advice weighing possible losses
repeated 29/31 times. Both kept the same six gains and screened out
four harms **and 11 gains**. Do not automatically discard advice on that
basis. In three of six unanimous edit choices the preferred version
did not consistently improve the original.

Both edits [kept every proposed passage](../hbq-revision-triples-v1/README.md#did-both-edits-keep-the-same-parts-of-the-original)
on the eight clean drafts, versus about 85% of other same-length wording.
Four of 16 edits still drew at least one new-defect flag. The unanimous
voice verdicts had no changed-anchor comparison.

Across [eight clean AI revision families](../hbq-revision-triples-v1/README.md),
the same edit won 15/16 fixed-order repeats but only 13/16 swaps.
CWR feedback won all four judgments on three drafts, generic feedback
on three, with two mixed. Against the original, two CWR edits and three
generic edits consistently improved without a voice loss or new defect.
All 64 clean edit assessments said voice was kept. No human labels.
[Selecting on one round and checking on the other](../hbq-revision-triples-v1/README.md#would-a-second-display-order-improve-edit-selection),
requiring both orders to agree kept the original 3/16 times. It yielded
15 better and zero adverse assessments, versus 19 better and zero or
two adverse for a single order. Agreement cost gains on these drafts.
In a [separate check with visible suggestions](../hbq-revision-targets-v1/README.md),
each feedback arm was the sole consistent improver twice on its own
targets. On 13 of 31 targets neither edit consistently improved the
original. On 12 targets both readings found the original already worked.
On [seven poetry proposals](../hbq-revision-targets-v1/README.md#does-changing-the-quotation-predict-improvement)
only the responding edit changed the exact quotation. None improved
the issue in both display orders; four worsened it. Treat wording
changes as evidence of editing, not of successful revision.

The [harder 24-poem imagery test](../hbq-imagery-detail-cross-v1/README.md)
passed four of six objects, below the five required. Clarity separated
all matched-length opening edits but used only grades 1 and 3. Ending
dependence favored the intended ending in 20/24 contrasts and tied four.
It preserved 158/276 strict orders with 83 persistent ties, 35 tie
changes and no reversals; 12 → 14 of 24 scores reached ceiling.
Synthetic only; no transfer recommendation.

On [12 crossed synthetic poems](../hbq-imagery-context-cross-v1/README.md),
ending dependence distinguished all six intended endings from swaps
twice, preserving 45/66 strict orders with 21 persistent ties. Clarity
stayed at ceiling on 24/24 ratings and tied all 66 pairs. Neither axis
drifted. These two ratings share a response; there are no human targets.

In the [four-family poetry revision experiment](../hbq-revision-criterion-probe-v1/README.md),
the existing image-interaction question, its graded replacement and
the brief-guided replacement each scored 24/24 at the ceiling. All
12 draft pairs tied twice in each arm. Showing a prior critique produced
one stable distinction, but no stable separation of the two edits.
There were no human quality labels. This is repeatability without useful
revision discrimination, not evidence for changing the rubric.

In the [revision study's feedback-target check](../hbq-revision-utility-later-cycles-v1/README.md#could-the-rubric-detect-improvement-on-the-feedback-targets),
all eight targeted criteria on the clean story and poem were already YES
on both original readings. All stayed YES under both revisions despite
wording changes. These judgments cannot tell whether the edits improved
already-passing passages. The exception excerpt showed the same ceiling.
In the [first round across twelve roots](../hbq-revision-utility-later-cycles-v1/README.md#first-round-was-there-a-failed-target-to-repair),
23 of 48 original target judgments had documented tools-off execution.
All 23 passed. Only two targets had that evidence across all three
versions, one in the exception stratum. A repair rate is undefined.
Across [all three cycles](../hbq-revision-utility-later-cycles-v1/README.md#same-version-and-question-across-all-three-cycles),
348/349 matched clean states repeated, but only one was a recurring NO.
The comparison covered 349 of 801 planned question–version combinations
on one story and one poem.

On [imagery pairs selected by a two-to-one reader majority](../hbq-poetry-confidence-reader-expansion-20261223/README.md#does-cwr-distinguish-poems-when-readers-agree),
other readers agreed about 91% of the time on both opened panels. The
canonical six-question score tied 89% and 95% of those scored pairs.
Confidence scored .772 and .656 versus direct vividness .670 and .613;
paired sensitivity ranges include losses. Reader splits reuse grades
and cannot establish grading repeatability.

On [11 earlier poems with both imagery and appeal ratings](../hbq-poetry-vividness-pilot-20261214/README.md#do-the-scores-separate-imagery-from-aesthetic-appeal),
image confidence tracked imagery on 15/17 pairs where the two reader
orders disagreed and 13/38 where they agreed. Overall it trailed direct
vividness .509 to .673 (difference −.164 [−.440, +.174]); it tied
0/55 versus 16/55. No matched repeat grades. Appeal is not a measure
of an individual image's contribution.

That advantage on opposing pairs [did not transfer to Chaudhuri](../hbq-chaudhuri-poetry-vividness-20261215/README.md#does-the-imagery-advantage-on-conflicting-rankings-transfer).
On 84 opposing pairs confidence scored .679 versus direct .762 and
words .815; on 213 agreeing pairs it scored .484 versus .735 and
.671. Across 297 strict pairs the confidence deficit to direct was
−.204 [−.365, −.039]. No matched repeat grades.

On the two on006648 panels' strong-majority pairs, over half the
canonical ties had identical verdicts; the
rest differed only in whether figurative language applied. Using two
imagery confidences to [break direct vividness ties](../hbq-poetry-image-components-20261223/README.md#should-imagery-confidence-break-direct-vividness-ties)
across all eligible pairs gained .050 and .031 on the two on006648
panels but lost .008 on Chaudhuri and .033 on Porter–Machery. All four
paired ranges include zero. Keep graded vividness and effectiveness
separate in further tests.

[Download the repeat comparison (CSV)](repeat-index.csv) or regenerate
all 155 rows from 26 public result files with Python 3.10+ in this directory:

```text
python -B repeat_index.py > repeat-index.csv
```

This companion to the historical benchmark index uses only the standard
library. It checks SHA-256 after normalizing CRLF to LF. Each row points
to its aggregate relative to `evaluation-results/`. Compare methods within
the same study, cohort and design. The rows share grades and items.

Read `stable_strict_rate` (how often a ranking persisted) alongside
`net_stable` (how often it persisted in the right direction, minus how
often in the wrong direction). On the later five HANNA stories the effect
domain held 78/100 rankings, but 72 of those were wrong both times:
net −.66. NAPLAN held 76/100, with 53 right and 23 wrong: net +.30.
These are ten story pairs each crossed with ten pairs of grades,
not 100 independent observations. A constant score gets zero on both
metrics. Zero net can also mean equal numbers right and wrong.

- Coverage is for the selected repeat panel. Floor and ceiling count exact
  endpoints among `score_count` scores, including both readings or every
  derived mean as applicable. Drift is mean absolute change as percentage
  points of the scale range over `drift_pairs` within-item comparisons.
- The four rank counts partition `rank_trials`. A three-cycle reversal
  takes precedence over an intermittent tie. The synthetic poetry rows use only
  within-form pairs and include changes of recorded settings. HANNA uses
  every pair of grades or every disjoint pair of two-grade means.
- Synthetic knowledge rows compare consistent and contradictory versions
  within each display order. The eight unknown-timing texts are excluded
  from numeric comparisons. One general repeat abstained on a contradiction,
  leaving seven matched ranks instead of eight. Read coverage with the rate.
- Synthetic repair rows separate eight partial from eight final repairs.
  Drift and endpoints repeat across these rows and cover all 16 passages
  or, for target, all 48 individual lines. Lines requires every line to
  pass; fraction is the share passing. Target compares the changed line.
- Synthetic edit rows separate four losses from four preservations per
  form for ranks. The same drift and endpoint counts for **all 16 texts**
  appear on both rows; do not add them. Strict order can favor either
  version. A tie on a preservation can be desirable; use the linked
  report to distinguish two passes from two failures.
- Synthetic imagery rows labeled “fixed context” compare two details
  for role (four contrasts) and each detail with the plain line for
  vividness (eight contrasts). Drift and endpoints cover all 12 poems.
  The [sensory increment](../hbq-imagery-increment-v1/README.md) rows
  compare two clues with two controls for role (eight contrasts) and
  two detailed lines with a restatement for sensation (four contrasts).
  The feature prompt measures precision; the increment prompt measures
  what is newly sensed. Drift and endpoints cover all eight texts,
  including the short clue not used in the sensory comparisons.
  The [two-link test](../hbq-imagery-two-links-v1/README.md) compares
  single-link contexts against neither for role, and varies one end
  at a time for answer and action (eight contrasts each). The split
  prompt kept all eight role rankings twice versus seven for the feature
  prompt. Both passed only three of four complete image tests. Both
  always gave maximum vividness; no vividness ranking was planned.
  Other synthetic imagery rows hold the image fixed across two contexts.
  Counts are per poem for drift and endpoints, per image for rank changes.
  Stable strict includes either direction. In the [ending swaps](../hbq-imagery-context-cross-v1/README.md)
  use preserved all six intended distinctions. When [detail varied](../hbq-imagery-detail-cross-v1/README.md),
  use preserved nine of twelve, tied once on both readings and changed
  tie status twice. Clarity tied across contexts throughout. The detail
  study's main report also gives all-pairs counts, a different denominator.
- Reader credit uses `reader_trials` comparisons per imagery, metaphor, CoheSentia or LAMP pass or
  across all HANNA grades or means. Only strict reader pairs contribute.
  Divide correct and wrong repeat counts by `strict_reader_rank_trials`,
  not by the count of stable rankings. Blank reader fields mean unavailable.
- The two citation cohorts restrict **all** rank counts to strict
  reader-mean pairs. Of 41 planned poems, 38 had ratings and usable
  citations on both readings; 24 had both questions citing evidence on
  each reading. They reuse the original imagery grades. For cited word
  count, endpoint and percentage drift fields are blank because there is
  no common upper bound. Raw mean drift was 1.13 and .29 words respectively.
- The two CoheSentia citation caps reuse the same 12 selected stories.
  The seven “rated imagery” rows compare 40 poems on 779 strict reader
  pairs only. Unlike the 41-poem rows, these exclude one unrated poem
  from drift and endpoint counts. Tie-breaks leave the base scores intact.
- For the four tie-break rows, `net_gain` compares net stable with the
  untouched grade. `fixed_tie_gain` counts the contribution from pairs
  tied on both base readings. `remaining_gain` removes this contribution;
  `remaining_low` and `remaining_high` are paired bootstrap percentiles.
  All use the full strict-pair denominator. Even the remainder depends
  on the lookup; it does not show that the judge improved.
- Net is available in 69 rows. For 33, `net_low` and `net_high` give
  paired bootstrap percentiles from the source, with undefined resamples
  counted in `net_undefined_draws`. We do not subtract marginal interval
  endpoints to invent missing net ranges.
- Italian metaphor rows reuse the same 22 expressions. Alone and in-context
  scores range from 1 to 5. Change scores subtract the isolated rating
  from the contextual rating in each pass and range from −4 to +4.
  Their intervals resample six authors, not individual readers.
- Range columns give 95% bootstrap intervals for CoheSentia, metaphor and
  reader imagery where reported, or descriptive
  omission ranges by prompt for single-grade HANNA and by group for LAMP.
  Blank ranges are not
  zero uncertainty. Two-grade means are recombinations of existing grades,
  not additional model calls. See each source report for provenance and limits.

**[Compatible images can still be clichés](../hbq-evidence-census-pass-c-v1/README.md#can-compatible-images-still-be-clichés).**
Both saved judges passed compatibility but flagged default metaphors
twice on 4/11 LAMP passages. Grok's default-metaphor answers were all
NO on both readings. Compatibility gave .55 → .45 credit for Grok
and .50 → .55 for Sol on ten professional passage comparisons, with
six and four persistent ties respectively. These are whole-passage
preferences, not human ratings of the metaphors.

**Strict rankings can be consistently wrong.** On [LAMP Batch-3/5](../hbq-evidence-census-pass-c-v1/README.md),
the historical R391 rule kept nine of ten Grok orders, but four opposed
the professional majority both times. For Sol it kept seven, down from
eight at baseline, with four correct twice instead of five. All six rows
use the same 11 of 12 passages and ten within-group comparisons; one
incomplete passage removes two pairs. [Bounding all scorable completions](../hbq-evidence-census-pass-c-v1/README.md#could-the-missing-sol-answers-reverse-that-decision)
leaves Sol baseline with five correct orders twice versus four each
for R391 and scene on 12 pairs. Neither alternative can beat baseline
on repeat credit. Compare rules within judge. They
reuse the same grades and are distinct from the compact comparison below.

[Requiring both judges to agree twice](../hbq-evidence-census-pass-c-v1/README.md#can-four-agreeing-rankings-screen-out-mistakes)
retained six of ten R391 comparisons: three right and three wrong.
Two wrong orders contradicted all three professionals. The baseline
retained two right and three wrong; the scene variant one right and
three wrong. Agreement across judges and passes did not reliably
identify which rankings to show.

**Zero reversals can conceal lost distinctions.** On the same 12 selected
CoheSentia stories, canonical CWR never reversed a pair, but tied 15 pairs
twice and lost seven more strict orders. Direct coherence preserved 63 strict
orders versus 44 for CWR. The confidence projection preserved 61 and matched
readers on both passes for one more pair than direct. Its scores moved more.

On the [nine strict pairs inside the first-pass ceiling group](../hbq-cohesentia-repeatability-20261215/README.md#where-did-the-stable-gain-come-from),
confidence and direct agreed with each other twice on every pair, including
one shared error. Below the ceiling confidence and canonical CWR made the
same six correct and three incorrect choices twice. Overall confidence
minus direct net stable was +.044 [−.146, .364].

| CoheSentia method | Human credit, first → repeat | Correct both / 45 | Strict order retained / 66 | Reversed | Tied twice / became tied / broke tie | Mean absolute drift [95% range] | Exact / near ceiling, first → repeat |
|---|---:|---:|---:|---:|---:|---:|---:|
| Canonical CWR | .767 → .789 | 30 | 44 | 0 | 15 / 7 / 0 | 4.00 [1.94, 5.96] | 6 / 6 → 7 / 7 |
| Confidence projection | .867 → .889 | 39 | 61 | 2 | 3 / 0 / 0 | 3.60 [2.06, 5.09] | 0 / 5 → 0 / 6 |
| Direct coherence | .867 → .844 | 38 | 63 | 1 | 0 / 1 / 1 | 1.33 [0.67, 2.08] | 0 / 5 → 1 / 5 |

Two separate gradings covered all 12 stories per method; the projection
reuses each pass's CWR answers. All 66 pairs count for stability. Twenty-one
tied trained-rater means leave 45 for alignment. Human credit gives a model
tie half credit; “correct both” requires two matching strict orders. Scores
use 0–100 for drift (projection multiplied by 100). All methods had zero
exact and near floors in both passes. Near endpoints include the outer 10%.
These 12 stories were selected after first-pass results, six at the CWR
ceiling and six below it. [Paired uncertainty and source](../hbq-cohesentia-repeatability-20261215/README.md#which-orders-survive-and-agree-with-readers).

**Candidate decision:** retain the confidence projection as a diagnostic.
Versus direct, its both-correct advantage was +2.2 percentage points
[−11.1, +18.8], with +2.27 points more mean absolute drift [+0.70, +3.73].
This selected comparison does not justify replacing direct or canonical scores.

| HANNA, five gradings per story | Human ρ of repeat means | Mean absolute pairwise drift, % of scale | Drift minus CWR, percentage points [95% interval] |
|---|---:|---:|---:|
| CWR, mixed versions | −.041 | 2.53 | reference |
| Compact analytic | .500 | 0.91 | −1.62 [−3.12, +0.73] |
| Holistic anchored | .500 | 0.91 | −1.62 [−3.11, +0.81] |
| Cambridge | .629 | 2.95 | +0.43 [−0.28, +1.20] |
| NAPLAN | .626 | 3.06 | +0.53 [−0.56, +1.93] |
| Oregon | .032 | 3.27 | +0.74 [−0.69, +2.41] |

All six methods covered 11/11 stories (330/330 cells). Compact and holistic
had only two distinct repeat means and were constant on the later five
stories. Their small drift is not a useful ranking win. CWR's pooled ρ is
non-primary: .714 on six original-version stories and −.872 on five different
later-version stories. The [10-prompt paired bootstrap](../hbq-multisample-repeatability-v1-completed-result-v1/README.md)
does not separate any competitor's drift from CWR.

**How often did a stable order match readers?** On the later five HANNA
stories, CWR retained 58 strict orders across pairs of passes. Only six
matched the human ordering both times; **52 were consistently wrong**.
Compact and holistic stayed at the floor for all 25 scores each. Neither
offered a single strict ranking.

On those later stories, [checking a third reading](../hbq-multisample-human-direction-v1/README.md#does-agreement-on-two-readings-predict-a-useful-third)
shows why agreement alone is risky. Four of ten story pairs opposed the
human aggregate on **all five** CWR grades. Of 348 orders selected by
two agreeing readings across all ordered triples, 312 persisted on the
third but only 24 both persisted and matched readers. Selecting the
same number by first-reading score gap gave the same joint rate, .069.

The [four persistently wrong orders](../hbq-multisample-human-direction-v1/README.md#did-penalties-cause-the-persistent-errors)
share one story and all predate penalties. On the later five stories
the zero floor raised credit from .140 to .230 by tying 12 wrong and
three correct orders. It corrected none. On the original six stories
penalties improved credit from .640 to .800 before clipping. Neither
cohort supports a general fix through removing the floor or penalties.

The [same-reader check](../hbq-multisample-human-direction-v1/README.md#did-the-same-readers-prefer-the-other-story)
retained two of those four human directions, reversed one and tied one.
On the nine later pairs with a strict common-reader reference, CWR credit
was .256 against the full aggregate and .367 against the common readers.
The difference is sensitivity to who rated each story, not a scoring gain.

On [three persistent CWR errors with strict shared-reader orders](../hbq-multisample-human-direction-v1/README.md#which-competitor-components-helped-on-persistent-errors),
NAPLAN matched 12/15 and Cambridge 11/15, versus CWR 5/15. But changing
the reader mix reversed whether spelling and cohesion helped NAPLAN.
Those selected errors do not support component weights or revision advice.

| HANNA cohort and method | Per-pass reader credit | Stable strict (correct both) | Reversed | Tied twice / changed tie state | Drift, % of scale | Floor exact / near | Ceiling exact / near |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original 6 · CWR 1.0.0 | .793 | 115 (101) | 31 | 0 / 4 | 2.65 | 4 / 23 | 0 / 0 |
| Pooled depth | .753 | 57 (57) | 1 | 40 / 52 | 3.94 | 3 / 24 | 0 / 1 |
| Balanced depth | .753 | 57 (57) | 1 | 40 / 52 | 4.35 | 3 / 23 | 0 / 1 |
| Effect domain | .693 | 86 (69) | 6 | 22 / 36 | 2.56 | 0 / 0 | 0 / 0 |
| Compact and holistic, each | .667 | 50 (50) | 0 | 100 / 0 | 1.67 | 25 / 25 | 0 / 0 |
| Cambridge | .927 | 124 (124) | 8 | 2 / 16 | 2.92 | 0 / 0 | 0 / 0 |
| NAPLAN | .873 | 136 (124) | 10 | 0 / 4 | 3.05 | 0 / 0 | 0 / 5 |
| Oregon | .953 | 136 (136) | 0 | 6 / 8 | 2.89 | 1 / 10 | 0 / 1 |
| Later 5 · CWR 1.2.1 | .230 | 58 (6) | 4 | 22 / 16 | 2.38 | 15 / 20 | 0 / 0 |
| Pooled and balanced depth, each | .300 | 40 (0) | 0 | 60 / 0 | 3.00 | 20 / 20 | 0 / 0 |
| Effect domain | .150 | 78 (6) | 0 | 6 / 16 | 4.86 | 3 / 4 | 0 / 0 |
| Compact and holistic, each | .500 | 0 (0) | 0 | 100 / 0 | 0.00 | 25 / 25 | 0 / 0 |
| Cambridge | .640 | 67 (48) | 10 | 1 / 22 | 3.00 | 0 / 1 | 0 / 0 |
| NAPLAN | .640 | 76 (53) | 9 | 1 / 14 | 3.06 | 0 / 0 | 0 / 0 |
| Oregon | .420 | 47 (15) | 14 | 9 / 30 | 3.73 | 1 / 5 | 0 / 0 |

The [depth projections](../hbq-multisample-human-direction-v1/README.md#does-the-psychdepth-score-transfer)
reuse the five CWR grades. On the later stories, moving from .230 to .300
was entirely a move to ties: **every strict depth order was wrong**.
This tests broader HANNA reader agreement, not PDS repeatability.

All methods have 30 original and 25 later scores. The 15 and 10 story
pairs have distinct human means. Reader credit averages all five passes
(75 and 50 comparisons; model ties earn half). Stability compares the ten
pairs of passes for each story pair (150 and 100 comparisons). These reuse
the same stories and grades. Near endpoints include the outer 10%.
Omitting one prompt group at a time puts later CWR strict stability at
40–70% and correct-both at 0–20%. NAPLAN retained more strict orders than
CWR under every omission in both cohorts, but its later reader-credit
advantage ranged from −.333 to +.650. Keep it as a comparator; neither
these small panels nor pooled drift establish a general winner.
[Recount, sensitivity and limitations](../hbq-multisample-human-direction-v1/README.md#stability-of-the-original-grades).

**Candidate decision: do not default to two-pass averaging.** On the later
five stories, averaging two CWR grades reduced drift from 2.38 to 1.86
points and increased strict stability from 58% to 66%. Yet the fraction of
orders correct twice stayed at 6%. The entire increase came from consistently
wrong orders (52% to 60%). Reader credit fell from .230 to .190. The
original six stories showed a small increase (.793 to .800). A second
grading per score is not justified as an alignment fix by these data.
[Disjoint repeat pairs for all six methods](../hbq-multisample-human-direction-v1/README.md#does-averaging-two-grades-help).

**Poetry: fewer ties came with rank reversals.** Across [three saved
cycles](../hbq-poetry-native-descriptive-20261101/README.md#does-added-imagery-resolution-survive-three-readings)
on five synthetic free-verse poems, the six-question projection hit ceiling
12/15 times and kept 4/10 strict ranks with six persistent ties. Confidence
hit neither endpoint, sustained six strict ranks and reversed four. Compact
image relations kept four strict ranks and tied six throughout. On the
separate overall intersection, HBQ, holistic and POEMetric each kept 3/4
within-form ranks; compact kept 2/4. The rest stayed tied. Recorded settings
varied, and these poems have no human targets. Do not transfer these rates
to the reader panels or select confidence solely for breaking ties.
[Treating small gaps as ties](../hbq-poetry-native-descriptive-20261101/README.md#would-ignoring-small-confidence-gaps-help)
reduced reversals, but every tested six-question margin (1, 2 or 5 points)
lowered ordering credit on all four exposed reader panels. Keep the margin
out of scoring.

For other rows below, **matched repeatability is unavailable unless explicitly
reported**. In particular, the four imagery panels and the 51-story PsychDepth
domain vote do not provide a second same-condition grade for each method.
Different readers, personas, judges, order swaps, and batch changes test
different questions. Recomputing scores from a saved response is deterministic
replay. None counts as another grading. See [partial repeats and order controls](#repeatability-and-available-unmatched-controls).

**Batch context on one story:** [five readings per condition](../hbq-batch-stable-disagreement-v1/README.md#what-moved-the-observed-score)
gave a 1.824-point advantage for 24 leaves over one batch, including 1.564
points from YES/NO reversals. Mean absolute repeat differences within
conditions were larger (2.504 and 1.978). This cannot establish a better
batch size for human alignment or ranking.

### Other matched human comparisons

[Imagery calibration transfer](../hbq-poetry-image-components-20261223/README.md#does-calibration-transfer-between-the-two-on006648-panels):
fitting on 27 poems cut confidence MAE from .2655 to .0775 on 28 other
poems, still above the training median's .0721. Fitted word count had the
lowest point error (.0703) but tied every pair. The [corrected raw-error
intervals](../hbq-poetry-confidence-scoring-step-20261221/README.md#calibration)
supersede the original direct and midpoint intervals. No ordering result
changed.

The [frozen lexical imagery comparison](../hbq-poetry-perceptual-strength-20261223/README.md) adds a local word-norm baseline to four poetry panels. On ten Porter–Machery poems, perceptual strength earned .591 versus .193 CWR, .375 direct and .523 length among readers told all poems were AI-generated. Among readers told all were human-written, scores were .556, .189, .367 and .556 respectively. Both groups assessed the same poems; the baseline's lead did not hold consistently across other sources.

These examples orient the full table below; they are not a leaderboard or a
complete list of competitors. Each row uses its own matched cases, human
reference and metric. Pair-credit rules vary: most award half for a model tie and exclude human
ties; the PsychDepth row awards half when either side ties. Higher is better.

| Human reference and matched sample | Metric | CWR | Competitors and simple controls |
| --- | --- | ---: | --- |
| [TTCW](../hbq-ttcw-saved-coherence-v1/README.md), experts; 28/36 stories | Spearman | .712 | TTCW14 .423; type/token ratio .781 |
| [PsychDepth](../hbq-psychdepth-author-pds-20261214/README.md), five readers; 51/61 stories, 110/158 within-premise pairs | Equal-premise pair credit | .546 | Adapted PDS .603; historical GPT-4 PDS .631; word count .594 |
| [Kyoto](../hbq-kyoto-author-reader-20261216/README.md), reader enjoyment; 12/12 story identities | Spearman | −.007 | 20 historical model conditions +.069 to +.664; lexical token count +.821; **different text/context conditions** |
| [Chaudhuri poetry](../hbq-chaudhuri-poetry-vividness-20261215/README.md), readers; 25/25 poems, 299/300 strict pairs | Pair credit | .455 | Direct vividness .742; word count .711 |
| [on006648 poetry](../hbq-poetry-sensory-reader-20261216/README.md), readers; 27/27 poems, 351 strict pairs | Pair credit | .534 | Direct vividness .610; sensory specificity .540; word count .540 |
| [Ludic playability](../ludic-three-cohort-playability-20261217/README.md), experts; 105/120 stories, 5,170 strict pairs | Pair credit | .527 | Direct .676; source LPI .590; word count .483 |
| [CLEAR literary excerpts](../hbq-clear-literary-readability-20261216/README.md), teacher-estimated reading ease; 30/30, 435 strict pairs | Pair credit | .476 | Direct .479; Flesch .625; confidence projection .461 |
| [CoheSentia coherence](../hbq-cohesentia-coherence-20261215/README.md), trained raters; 49/49 stories, 815/1,176 strict pairs | Pair credit | .853 | Direct .914; confidence projection .902; word count .579 |
| [Plot-guided plausibility](../hbq-plotguided-plausibility-20261215/README.md), crowd; 40/40 stories, 718/780 strict pairs | Pair credit | .658 | Confidence projection .807; direct .789; source RoBERTa .744; word count .453 |
| [OpenMEVA ROC](../openmeva-roc-matched-development-v1/REPORT.md), readers; 38/50 planned within-opening pairs | Equal-opening pair credit | .856 | Direct .708; word count .491 |

The rows include results favoring CWR, direct judgments, and simple controls.
For example, the Ludic pooled direct advantage reverses in its final cohort's
same-generator subset; the Plot-guided confidence projection is a targeted
score derived from the same judgments, not a separately validated new rubric.
The populations, wording and models differ; historical PDS used different
models and three persona responses. See the detailed rows and their source
links below for uncertainty, missingness, ties and matched scale distributions,
including [floor and ceiling counts](#ties-floorceiling-and-missingness).
These are development or exposure-qualified findings, not independent
confirmation or a release decision.

| Panel and human reference | Matched availability and metric | CWR | Comparator or control | Δ | Source |
| --- | --- | ---: | ---: | ---: | --- |
| LudicMetrics remaining items, expert playability | 43/48 stories; 859 strict pairs | 0.594 | Direct 0.662; source LPI 0.548; words 0.407 | −0.069 vs direct | [remaining-item result](../ludic-remaining-playability-20261217/README.md); same-generator direct 0.521 vs CWR 0.583; frozen screen failed, shared source and experts |
| TTCW, expert binary-criterion means | 28/36 stories; Spearman | 0.712 | TTCW14 rubric 0.423 | +0.289 | [hbq-sol-ttcw-initial-development-20261026/README.md](../hbq-sol-ttcw-initial-development-20261026/README.md) |
| TTCW, expert means | 29/36 stories; Spearman | 0.686 | Holistic 0.181; Oregon 0.137; compact constant (undefined) | +0.505; +0.550; undefined | same |
| TTCW, expert-mean order | 36/36 pair comparisons, two orders; direct judge credit | — | Direct 0.847 | unavailable | same |
| TTCW, expert binary-criterion means | 28 stories; Spearman | 0.712 | Raw type/token ratio 0.781 | −0.069 | [hbq-ttcw-saved-coherence-v1/README.md](../hbq-ttcw-saved-coherence-v1/README.md) |
| TTCW, same 28 works | 22/36 within-plot pairs; pair-weighted expert-mean credit | 0.9091 | Direct pairwise 0.9091; TTCW14 0.7045; holistic 0.5455; compact 0.5000; Oregon 0.5682 | 0; +0.2045; +0.3636; +0.4091; +0.3409 | [matched aggregate](ttcw_matched_direct.json) |
| TTCW, same 28 stories | 22 within-plot pairs, 10 plots; equal-plot credit | 0.933 | Raw type/token ratio 0.867 | +0.067 | same |
| TTCW, same 28 stories | Spearman | 0.712 | Saved adjacent-segment embedding similarity −0.693 | +1.405 | same |
| TTCW, same 28 expert-mean stories | Spearman | 0.712 | Saved semantic distance 0.400 | +0.312 | [semantic distance](../hbq-ttcw-saved-distance-v1/README.md) |
| Kyoto, reader enjoyment; source-condition comparison | 12/12 story identities; 115 recorded responses across stories; Spearman | −0.0070 | 20 historical model conditions +0.0688 to +0.6643; lexical token count +0.8211 | −0.0758 to −0.6713 vs models | [20-condition source](../hbq-kyoto-author-reader-20261216/README.md); **text and context not reliably identical**; no interval |
| Kyoto, same story identities, reader pleasing style | 12/12; same reader source; Spearman | −0.0737 | 20 historical model conditions +0.1199 to +0.4827; lexical token count +0.6274 | −0.1936 to −0.5564 vs models | [same source](../hbq-kyoto-author-reader-20261216/README.md); different text/context conditions; no interval |
| HANNA `human_overall`, six-method repeat study | 11/11 stories, 10 prompt clusters; five repeats/method; Spearman of repeat means | −0.0410 pooled, non-primary | Cambridge 0.6287; NAPLAN 0.6256; compact 0.5000; holistic 0.5000; Oregon 0.0320 | −0.6697 vs Cambridge; −0.6666 vs NAPLAN | [completed aggregate](../hbq-multisample-repeatability-v1-completed-result-v1/README.md); CWR combines two versions on different stories; compact/holistic each have only two distinct item means; no alignment interval |
| PsychDepth, five recurring undergraduate readers | 53/61 stories, 600/790 pair-reader slots; equal-premise credit difference | — | Adapted PDS | −0.05562 | [hbq-psychdepth-reader-alignment-v1/README.md](../hbq-psychdepth-reader-alignment-v1/README.md) |
| PsychDepth, same 53 | Story-level Spearman with reader mean | 0.09870 | Adapted PDS 0.49010 | −0.39140 | same |
| PsychDepth, similar-length same-premise stories | 33 pairs / 34 stories / 9 premises; 165 reader slots; equal-premise credit | 0.519 | Historical GPT-4 PDS 0.690; GPT-3.5 PDS 0.656; current PDS 0.657; words 0.454 | −0.171; −0.136; −0.138; +0.066 | [length sensitivity](../psychdepth-length-matched-20261217/README.md); 20% window reverses current PDS contrast; nested selected sets and different model conditions |
| PsychDepth, 51-story current-runtime subset | 110 pairs; equal-premise credit | 0.5457 | PDS 0.6030; word count 0.5943 | −0.0573; −0.0486 | same |
| PsychDepth, same 51 | 110 pairs; equal-premise credit | 0.5457 | Raw type/token ratio 0.4917 | +0.0540 | [lexical controls](../hbq-psychdepth-reader-alignment-v1/lexical-controls-v1.json) |
| PsychDepth, same 51 and five readers | 110/158 pairs, 550/790 reader slots; equal-premise credit | 0.5457 | Author GPT-4 PDS 0.6307; GPT-3.5 PDS 0.6300 | −0.0850; −0.0843 | [historical matched outputs](../hbq-psychdepth-author-pds-20261214/README.md) |
| PsychDepth, same 51 and five readers | Leave-one-reader-out four-peer mean; 550/790 slots, equal-premise credit | 0.5457 | Other four readers 0.6540; adapted PDS 0.6030 | −0.1083; −0.0573 | [peer reference](../hbq-psychdepth-reader-peer-20261215/README.md); four ratings versus model outputs, not a ceiling |
| PsychDepth, same 51, reader empathy | 422 strict reader slots; pooled credit, 303 PDS ties | 0.514 | Adapted PDS 0.586 | −0.072 | [tie diagnostic](../hbq-psychdepth-tie-conditioning-20261215/README.md) |
| PsychDepth empathy, PDS-untied subset | 119 of 422 strict reader slots, selected by PDS | 0.622 | Adapted PDS 0.807 | −0.185 | same; conditional, not representative |
| French generated poetry, crowd imagination | 19/20 poems, 162 strict pairs | Six-leaf canonical 0.4815; confidence projection 0.4691 | Direct 0.6759; word count 0.6049 | CWR − direct −0.1944 | [matched diagnostic](../hbq-french-poetry-imagination-20261215/README.md) |
| Porter–Machery poetry, no-authorship-frame reader imagery | 10/10 poems; 45/45 strict reader-mean pairs | Six-leaf image 0.2556 | Direct vividness 0.3667; words 0.4667 | Direct − CWR +0.1111; direct − words −0.1000; screen failed | [matched result](../hbq-porter-machery-poetry-imagery-20261216/README.md); imagery and vividness differ |
| Chaudhuri English poetry, reader vividness | 25/25 poems; 299/300 strict reader-mean pairs | Six-leaf image 0.4548 | Direct 0.7425; words 0.7107; source DSI 0.5251; source LD 0.2742 | CWR − direct −0.2876 | [matched result](../hbq-chaudhuri-poetry-vividness-20261215/README.md) |
| Chaudhuri, same 25 reader-mean poems | 54 pairs where direct and length oppose | — | Direct 32/54; length 22/54 | All-pair direct − length +0.0318; conditional interval [−0.1010, +0.1533] | [post-hoc disagreement](../hbq-chaudhuri-poetry-vividness-20261215/README.md#direct-vividness-versus-length); descriptive subset |
| Chaudhuri, same 25 reader-mean poems | Post-hoc mean absolute error, 1–7 | CWR linearly rescaled 1.857 | Direct 0.745; fixed midpoint 0.883 | Direct − midpoint −0.1375 | [scale comparison](../hbq-chaudhuri-poetry-vividness-20261215/README.md#post-hoc-absolute-error); arbitrary CWR scale mapping |
| Chaudhuri, 96 individual readers | 21,685 strict reader–pair slots, 7,019 reader ties; equal-reader credit | Six-leaf image 0.4919 | Direct 0.6513; words 0.6246; other-reader mean 0.6809 | CWR − direct −0.1593 | [reader-level analysis](../hbq-chaudhuri-poetry-vividness-20261215/README.md#reader-level-comparison); peers average 91–95 readers |
| on006648 poetry, behavioral reader imagery | 27/27 poems, 351 strict pairs; 51 readers | Six-leaf CWR 0.534; sensory specificity 0.540 | Direct vividness 0.610; words 0.540 | Specificity - CWR +0.006; specificity - direct -0.070; screen failed | [held-out-item development](../hbq-poetry-sensory-reader-20261216/README.md); shared reader pool |
| on006648 poetry, post-hoc confidence | 27/27 poems; 351 strict pairs | Canonical 0.534; confidence projection 0.692 | Direct vividness 0.610; words 0.540 | Confidence − canonical +0.158; − direct +0.083 | [confidence sensitivity](../hbq-poetry-sensory-reader-20261216/README.md#post-hoc-confidence-projection); previously exposed reader data; conditional interval versus direct crosses zero; earlier matched and French results differ |
| on006648 same 27, post-hoc mapped absolute error | 27 poems; 0–1 mapped MAE (lower better) | Canonical 0.306; confidence 0.237 | Direct 0.127; midpoint 0.188 | Confidence − direct +0.110 | [absolute-scale sensitivity](../hbq-poetry-sensory-reader-20261216/README.md#absolute-scale-sensitivity); assumed scale alignment; exposed sample |
| Three poetry panels, near-length pairs | Same panels: 52 / 61 / 8 strict pairs | CWR 0.452 / 0.500 / 0.188 | Direct 0.702 / 0.631 / 0.313; words 0.452 / 0.418 / 0.125 | Direct − words +0.250 / +0.213 / +0.188 | [retrospective length restriction](../poetry-near-length-sensitivity-20261217/README.md); only Chaudhuri intervals exclude zero, smallest panel sparse |
| on006648 same 27 poems, individual behavioral readers | 11,769 strict reader–pair slots; equal-reader credit | Six-leaf CWR 0.523; sensory specificity 0.518 | Direct vividness 0.561; words 0.503; other-reader mean 0.644 | Direct − CWR +0.038; direct − peers −0.083 | [individual-reader sensitivity](../hbq-poetry-sensory-reader-20261216/README.md#agreement-with-individual-readers); peers use 43–50 ratings |
| on006648 same 27 poems, individual readers, post-hoc confidence | 11,769 strict reader–pair slots; 51 readers; equal-reader credit | Canonical 0.523; confidence 0.600 | Direct 0.561 | Confidence − canonical +0.077; confidence − direct +0.039; conditional interval versus direct crosses zero | [matched sensitivity](../hbq-poetry-confidence-individual-readers-20261217/README.md); same exposed readers, no independent confirmation |
| on006648 poetry expansion, behavioral reader imagery | 28/28 poems, 377/378 strict pairs, one reader tie | Six-leaf image 0.5119 | Direct vividness 0.5650; words 0.5411 | Direct − CWR +0.0531; direct − words +0.0239 | [expansion follow-up](../hbq-poetry-imagery-expansion-20261221/README.md); same source and reader pool; primary screen passed; conditional intervals include zero |
| on006648 poetry expansion, secondary confidence projection | Same 28 poems and 377 strict pairs | Canonical 0.5119; confidence projection 0.5915 | Direct vividness 0.5650; words 0.5411 | Confidence − canonical +0.0796; − direct +0.0265; − words +0.0504 | same; secondary screen passed; uncalibrated six-leaf projection, conditional intervals include zero |
| Cardillo sentence imageability ablation | 44/44 items; 940/946 strict reader-mean pairs, six human ties | Selective ablation 0.6516 | Direct judgment 0.6383; word count 0.4899 | Ablation − direct +0.0133; ablation − words +0.1617 | [sentence ablation](../cardillo-sentence-imageability-ablation-20261221/README.md); published sentence means, rater count/sharing unknown; +0.05 and motion-metaphor screens failed; interval includes zero |
| English poetry, reader aesthetic appeal | 11/12 poems; Spearman | −0.270 | Direct 1–7 appeal evaluator +0.387; post-hoc TTR +0.270 | −0.657; −0.540 | [hbq-poetry-reader-alignment-v1/README.md](../hbq-poetry-reader-alignment-v1/README.md) |
| English poetry, same 11 | 55 dependent pairs; credit | 0.436 | Direct 0.609 | −0.173 | same |
| StoryER WP200, author-file reference ordering | 11/12 stories; 47 strict common pairs, eight tied reference pairs | 0.617 | Direct 0.745; words 0.681; mechanics-omitted 0.660 | −0.128; −0.064 | [rank-only pilot](../storyer-wp200-pilot-20261216/README.md); conditional story-bootstrap ranges vs direct [−0.371, +0.056], vs words [−0.389, +0.242]; transformation of stored 0–1 reference unknown |
| Stories in the Wild, reader liking | 17/18 CWR; 20/25 pairs, five groups; equal-group credit | 0.667 | Effect 0.443; direct 0.593; words 0.687 | Effect − CWR −0.223 | [matched comparison](../hbq-sitw-reader-pilot-v1/README.md#post-hoc-effect-domain-comparison) |
| Stories in the Wild, reader coherence | Same 17; 19/25 pairs, four groups | 0.438 | Effect 0.385; direct 0.302; words 0.333 | Effect − CWR −0.052 | same |
| Stories in the Wild, reader creativity | Same 17; 21/25 pairs, five groups | 0.767 | Effect 0.450; direct 0.763; words 0.760 | Effect − CWR −0.317 | same |
| Stories in the Wild, reader grammaticality | Same 17; 18/25 pairs, five groups | 0.880 | Effect 0.680; direct 0.570; words 0.660 | Effect − CWR −0.200 | same |
| Shared-Character, reader interestingness | 12/12 stories, 63/66 strict pairs | 0.7302 | Direct 0.6349; word count 0.5556 | +0.0952; +0.1746 | [matched study](../shared-character-matched-development-v1/REPORT.md) |
| Shared-Character, reader clarity | Same 12 stories, 65/66 strict pairs | Full CWR 0.7385 | Direct 0.7769; words 0.5846 | −0.0385; +0.1538 | [clarity study](../shared-character-clarity-development-v1/README.md) |
| Shared-Character, same clarity pairs | Seven-leaf development arm | Canonical 0.6846; confidence heuristic 0.7846 | Direct 0.7769 | −0.0923; +0.0077 | same |
| Shared-Character, same clarity pairs | 12/12 stories; 65/66 strict pairs; post-hoc direct-first tie-break | Seven-leaf confidence tie-break 0.8308; full-CWR tie-break 0.8000 | Direct 0.7769; direct-then-length 0.8000 | Seven-leaf − direct +0.0538; seven-leaf − length tie-break +0.0308 | [tie-break comparison](../shared-character-hybrid-20261216/REPORT.md); selected, dependent pairs |
| Shared-Character natural-story follow-up, reader clarity | 32/32 stories; 468/496 strict pairs | Seven-leaf confidence tie-break 0.4509 | Direct 0.4893; direct-then-length 0.4530; words 0.4786 | Candidate − direct −0.0385; candidate − length tie-break −0.0021; frozen +0.03 screen failed | [matched follow-up](../shared-character-natural-followup-20261216/REPORT.md); shared source and readers |
| Shared-Character natural stories, standalone clarity scores | Same 32/32, 468 strict pairs | Canonical 0.5053; confidence 0.4455 | Direct 0.4893; shorter first 0.5214 | Confidence − canonical −0.0598 (95% story range −0.167 to +0.048); ties 357 → 33, low/high unchanged 0/28, independent repeats unavailable | [134 correct vs 190 incorrect tie resolutions](../shared-character-natural-followup-20261216/REPORT.md#where-the-standalone-projection-lost-agreement); [IDEST: 174 vs 97](../hbq-idest-comprehensibility-holdout-20261214/README.md#where-the-ranking-gain-came-from); post-hoc, different reader questions |
| IDEST, reader comprehensibility | 23/24 translated micro-stories, 251/276 strict pairs | Seven-leaf module 0.4861 | Direct 0.6594; inverse word count 0.5478 | −0.1733; −0.0618 | [IDEST study](../idest-comprehensibility-development-v1/REPORT.md) |
| IDEST, same 251 strict pairs | Post-hoc seven-leaf confidence heuristic | 0.5896 | Direct 0.6594; canonical 0.4861 | −0.0697; +0.1036 | [confidence exploration](../idest-confidence-probability-exploration-v1/README.md) |
| IDEST holdout, reader comprehensibility | 70/72 stories, 368/396 planned pairs; equal-language credit | Seven-leaf canonical 0.5664; confidence projection 0.6725 | Direct 0.6176; inverse length 0.5908 | Candidate − canonical +0.1061; candidate − direct +0.0549 | [within-source holdout](../hbq-idest-comprehensibility-holdout-20261214/README.md) |
| IDEST holdout, post-hoc direct-first tie-break | Same 70/72 stories, 368 strict pairs; equal-language credit | Direct then confidence 0.6854 | Direct 0.6176; confidence 0.6725; direct then shorter 0.6994 | Hybrid − direct +0.0678; hybrid − shorter −0.0140 | [Tie-break sensitivity](../idest-direct-tiebreak-20261217/README.md); [simple controls](../tiebreak-simple-controls-20261217/README.md); post-hoc; both conditional intervals cross zero |
| CLEAR, teacher-estimated reading ease | 30/30 literary excerpts; 435 strict pairs | Seven-leaf canonical 0.476; confidence 0.461 | Direct 0.479; Flesch 0.625; inverse words 0.547 | Confidence − direct −0.018; confidence − Flesch −0.164; screen failed | [source-distinct screen](../hbq-clear-literary-readability-20261216/README.md); 28/30 CWR scores near ceiling; estimates are not student tests |
| CLEAR, post-hoc direct-first tie-break | Same 30 excerpts, 435 strict pairs | Direct then confidence 0.4736 | Direct 0.4793; direct then shorter 0.5069; direct then Flesch 0.5701; Flesch alone 0.6253 | Hybrid − direct −0.0057; hybrid − Flesch-tie-break −0.0966 | [Tie-break sensitivity](../clear-direct-tiebreak-20261217/README.md); [simple controls](../tiebreak-simple-controls-20261217/README.md); teacher-estimated student ease; intervals cross zero |
| CLEAR, same excerpts, outcome-exposed pairwise pilot | 13/15 fixed pairs stable across both orders | Canonical 0.423; confidence 0.308 | New pairwise 0.462; saved direct 0.346; Flesch 0.615; inverse words 0.385 | Pairwise − direct +0.115; pairwise − Flesch −0.154; screen failed | [pairwise pilot](../hbq-clear-literary-readability-20261216/README.md#target-aligned-pairwise-development-pilot); two order disagreements, selected stable subset |
| CoheSentia, trained-rater holistic coherence | 49/49 stories; 815/1,176 strict pairs | Seven-leaf canonical 0.8534; confidence projection 0.9018 | Direct 0.9141; words 0.5785 | Projection − canonical +0.0485; projection − direct −0.0123; predeclared screen not met | [prospective source-distinct study](../hbq-cohesentia-coherence-20261215/README.md) |
| LudicMetrics, expert backstory playability | 33/36 backstories; 498 strict pairs | Nine-leaf custom canonical 0.5181; confidence projection 0.5743 | Direct 0.7209; author LPI 0.5974; words 0.4568 | Projection − canonical +0.0562; projection − direct −0.1466; screen failed | [matched diagnostic](../ludic-playability-20261216/README.md) |
| LudicMetrics held-out-item follow-up, expert playability | 29/36 cases, 377 strict pairs | Nine-leaf CWR 0.447; choice-and-hook candidate 0.497 | Direct 0.712; author LPI 0.686; words 0.607 | Candidate − direct −0.215; frozen screen failed | [matched follow-up](../hbq-ludic-table-entry-20261216/README.md); same-source development |
| LudicMetrics, all three saved studies | 105/120 stories; 5,170 strict expert-mean pairs; 994 same-generator | CWR 0.527 pooled / 0.464 same-generator | Direct 0.676 / 0.555; LPI 0.590 / 0.495; words 0.483 / 0.511 | Direct − CWR +0.149 pooled / +0.091 same-generator | [three-cohort analysis](../ludic-three-cohort-playability-20261217/README.md); overlaps other Ludic rows; final cohort reversed within-generator comparison |
| LudicMetrics, direct-score tie-break sensitivity | Same 105 cases; 5,170 strict pairs / 994 same-generator | Direct then CWR 0.662 / 0.516 | Direct 0.676 / 0.555; then LPI 0.681 / 0.551; then words 0.697 / 0.569 | CWR tie-break − direct −0.014 / −0.039 | [retrospective analysis](../ludic-direct-tiebreak-20261217/README.md); fixed expert means, no independent confirmation |
| LudicMetrics, same 105 stories, expert openness / conflict | 5,110 / 5,148 strict expert-mean pairs | CWR 0.506 / 0.508 | Direct 0.625 / 0.621; LPI 0.573 / 0.580; words 0.477 / 0.485 | CWR − direct −0.119 / −0.113 | [exploratory construct audit](../ludic-construct-audit-20261217/README.md); same-generator results near chance, reused experts; not separate confirmation |
| LudicMetrics, both saved studies pooled | 62/72 backstories; 1,781 strict expert-mean pairs; 338 within generator | Nine-leaf CWR 0.483 pooled / 0.399 within generator | Direct 0.707 / 0.581; author LPI 0.637 / 0.559; words 0.535 / 0.518 | Direct − CWR +0.223 pooled / +0.182 within generator | [pooled analysis](../ludic-pooled-playability-20261217/README.md); same cases as two preceding rows, not new samples |
| LudicMetrics, three-cohort individual experts | 105/120 stories; 3,455 strict co-rated slots, 24 rater keys; equal-expert credit | CWR 0.499 | Direct 0.621; LPI 0.527; words 0.500; other-expert mean 0.632 | Direct − CWR +0.122; direct − other experts −0.011 | [individual-expert analysis](../ludic-individual-105-playability-20261217/README.md); reused same stories/raters, multiple ratings support peer |
| LudicMetrics, individual expert sensitivity | 62/72 backstories; 24 pseudonymous expert keys; 1,104 strict co-rated slots over 545 distinct pairs | Nine-leaf CWR 0.444, equal-expert credit | Direct 0.625; author LPI 0.525; words 0.557; other-expert mean 0.632 | Direct − CWR +0.182; direct − other experts −0.007 | [expert sensitivity](../ludic-expert-reliability-20261217/README.md); shared experts and 2–14 peer ratings per story |
| LudicMetrics, same-source pairwise | 12/17 strict expert-mean pairs; both display orders | Nine-leaf CWR 0.625; choice-and-hook 0.542 | Pairwise 0.833; saved direct 0.792; author LPI 0.833; words 0.583 | Pairwise − direct +0.042; fixed +0.05 screen failed | [matched development](../hbq-ludic-pairwise-development-20261216/README.md); 3/17 order reversals, expert ratings already exposed |
| CoheSentia, selected 12-story repeat subset | 45/66 strict trained-rater-mean pairs, same reference in both passes | Canonical 0.767 / 0.789; confidence 0.867 / 0.889 | Direct 0.867 / 0.844 | Confidence − direct 0 / +0.044 | [repeat analysis](../hbq-cohesentia-repeatability-20261215/README.md#alignment-on-the-repeated-subset); post-hoc, ceiling-balanced subset |
| CoheSentia same-source prospective follow-up, holistic coherence | 32/32 stories; 401/496 strict pairs | Canonical 0.8342; projection 0.8504; direct-first/CWR 0.8529 | Direct 0.8329; direct-then-words 0.8454; words 0.4302 | Candidate − direct +0.0199501; prespecified +0.02 screen failed | [follow-up result](../hbq-cohesentia-direct-tiebreak-20261215/prospective/README.md) |
| Chiang–Lee cohesion, three-teacher mean | 48/48 fragments, 20/24 strict within-prompt pairs | Seven-leaf canonical 0.95; direct-first/CWR tie-break 0.95 | Direct 0.95; word count 0.40 | Candidate − direct 0; screen failed | [matched study](../hbq-chiang-lee-cohesion-20261216/README.md); post-hoc: all pairs cross source-labeled human/generated |
| SNaC, human-marked coherence text in generated-summary segments | 24/24 segments; 17/24 eligible; macro marked-character overlap F1 | Seven-leaf CWR 0.227 | Direct 0.154; whole segment 0.535 | CWR − direct +0.074; CWR − whole segment −0.308; screen insufficient | [segment study](../hbq-snac-segment-coherence-20261215/README.md) |
| Plot-guided ROC, five crowd plausibility ratings | 40/40 stories; 718/780 strict pairs | Seven-leaf canonical 0.6581; confidence projection 0.8071 | Direct 0.7890; source RoBERTa 0.7437; words 0.4533 | Projection − canonical +0.1490; projection − direct +0.0181; narrow practical screen met | [prospective source test](../hbq-plotguided-plausibility-20261215/README.md) |
| Plot-guided next 40, five ratings per story | 40/40 stories; 674/780 strict pairs | Local tie-break 0.8702; seven-leaf canonical 0.8220 | Direct 0.8657; full tie-break 0.8865; direct-then-length 0.8464; words 0.3116; source model 0.8234 | Local minus direct +0.0045, below the fixed +0.03 screen | [same-source follow-up](../hbq-plotguided-local-followup-20261216/README.md) |
| Plot-guided next 40, same-reader sensitivity | Same 40 stories; 1,889 strict reader–pair slots, 756 ties, 10 eligible readers | Direct then local 0.920; then full 0.925 | Direct 0.897; other-four-reader peer 0.935 | Local/full − direct +0.022 / +0.028 | [retrospective same-reader analysis](../plotguided-followup-reader-sensitivity-20261217/README.md); equal-reader weighting; shared texts/readers; original screen failed |
| Next Chapter, crowd coherence | 47/48 stories, 61/72 strict pairs, 12 contexts; equal-context credit | Seven-leaf canonical 0.7611; confidence 0.7833 | Direct 0.7889; shorter 0.5500; post-hoc lower repetition 0.6375 | Candidate - canonical +0.0222; candidate - direct -0.0056 | [frozen cross-source screen](../hbq-nextchapter-coherence-20261214/README.md) |
| Next Chapter, repetition-enriched crowd development | 16 stories, 22/24 strict pairs, four contexts; equal-context credit | Seven-leaf canonical 0.7333 | Original direct 0.7500; repetition-aware direct 0.7833; lower repetition 0.7083; shorter 0.3583 | Candidate - original direct +0.0333 | [targeted development screen](../hbq-loop-aware-coherence-20261214/README.md) |
| Next Chapter ROC follow-up, crowd | 48/48 stories, 103/120 strict pairs, eight contexts; equal-context credit | Seven-leaf canonical 0.6505 | Original direct 0.6604; repetition-aware direct 0.7044; lower repetition 0.5480; shorter 0.4563 | Candidate − direct +0.0440; screen not met | [reserved follow-up](../hbq-loop-aware-coherence-roc-20261214/README.md) |
| Next Chapter ROC follow-up, in-house | 48/48 stories, 106/120 strict pairs, eight contexts; equal-context credit | Seven-leaf canonical 0.7339 | Original direct 0.7865; repetition-aware direct 0.7768; lower repetition 0.4993; shorter 0.6518 | Candidate − direct −0.0096 | same |
| English poetry, reader vivid imagery | 11/12 poems, 55/55 pairs; credit | Historical image domain 0.5000; anchored vividness 0.6364 | Direct vividness 0.6727 | Anchored − direct −0.0364 | [matched pilot](../hbq-poetry-vividness-pilot-20261214/README.md) |
| English poetry, reader imagery mean | 13/14 matched pairs, 12 strict; two pairwise orders | Image domain 0.5417 | Direct 0.3750; pairwise 0.4167 | CWR − direct +0.1667; pairwise − CWR −0.1250 | [matched imagery](../hbq-poetry-imagery-matched-20261215/README.md) |
| English poetry, same imagery pairs | Post-hoc confidence projection; 12 strict pairs | Projection 0.5000; canonical 0.5417 | Direct 0.3750; pairwise 0.4167 | Projection − canonical −0.0417 | [confidence follow-up](../hbq-poetry-imagery-matched-20261215/README.md#post-hoc-confidence-projection) |
| English poetry, same imagery pairs | 26/28 poems; 12/14 strict pairs; one reader tie, one held pair | Image diagnostic 0.5417 (11 model ties) | Counterfactual 0.3750 (1 tie); direct 0.3750 (3 ties); two-order pairwise 0.4167 | Counterfactual − CWR −0.1667; counterfactual − direct 0 | [counterfactual development test](../hbq-poetry-imagery-counterfactual-20261215/README.md) |
| DOC plot-outline interest, single-reader choices | 15/16 pairs; ten strict human choices; zero common eligible CWR pairs | Unavailable: 24/30 CWR outlines provisional | Direct both-orders 4/6 (four discordant); longer 6/10 | Not comparable; distinct denominators | [coverage study](../hbq-doc-plot-preference-20261215/README.md) |
| DOC standalone outline planning, reader interest | 23/24 pairs completed; 11 eligible; five common strict pairs | Bundle 0.80 | Two-order direct 0.60; length 0.60 | +0.20 each; screen insufficient | [continuation result](../hbq-doc-outline-holdout-20261215/README.md#continuation-result) |
| WPB, existing reader preferences | 7/7 selected pairs; matched-direction fraction | 3/7 | Direct pair judge 4/7; length 6/7 | −1/7; −3/7 | [hbq-wpb-seven-pair-development-v1/README.md](../hbq-wpb-seven-pair-development-v1/README.md) |
| LAMP, source-assessor majority | 1/5 groups; 3/15 planned pairs; mean majority credit | 2/3 | Compact 1/6 | +1/2 | [LAMP partial aggregate](lamp_partial_summary.json) |
| HANNA Fresh96, six reader dimensions, historical Grok | 32 items, 16 prompt groups; equal-group/dimension MAE | Direct baseline 1.04514; child20 0.74566 | Post-hoc constant 3: 0.75000 | Child20 − constant −0.00434; [intervals, endpoints and ranks](#did-child20-rank-stories-better); 192/192 coverage per arm | [historical confirmation](../../docs/RESULTS.md#fresh96-confirmation-the-retained-smaller-edit-holds-on-sol); direct prompts, not canonical CWR |
| HANNA Fresh96, six reader dimensions, historical Sol | Same 32 items and 16 prompt groups; equal-group/dimension MAE | Direct baseline 1.35009; child20 1.10781 | Post-hoc constant 3: 0.75000 | Child20 − constant +0.35781; [intervals, endpoints and ranks](#did-child20-rank-stories-better); baseline 191/192 coverage, child20 192/192; flagged baseline score retained | same; direct prompts, not canonical CWR |
| HANNA balanced development, six reader dimensions | 15/48 stories, 14/24 prompt groups; equal-group/dimension MAE | Direct baseline 1.0694; baseline +1 0.6766; child20 0.7401 | External Qwen 0.6071; reported GPT single 0.4742 and batch 0.6488; constant 3 0.9286 | GPT single − child20 −0.2659; source model/training uncertain and Qwen training includes matched prompts | [matched comparison](../hbq-hanna-external-gpt-20261216/README.md); not canonical CWR |
| HANNA balanced development, six reader dimensions | 48/48 stories; leave-one-prompt-group-out MAE | Direct baseline 1.2720; child20 0.8969; fitted baseline offsets 0.6372 | Fitted dimension constants 0.6296; fixed 3 0.8241 | Offset − fitted constant +0.0075; constant ties all same-prompt pairs | [post-hoc calibration](../hbq-hanna-prompt-calibration-20261216/README.md); direct judges, not canonical CWR |
| HANNA balanced development, reader coherence | 48/48 stories, 18/24 strict same-prompt pairs | Direct baseline 0.417; child20 0.417 | Adjacent similarity 0.389; one-apart similarity 0.500; words 0.611 | Child20 − adjacent +0.028; 31/48 feature inputs truncated; six reader ties excluded | [matched controls](../hbq-hanna-sentence-controls-20261216/README.md); direct judges, not canonical CWR |
| HANNA balanced development, six-dimension reader composite | 22/24 matched pairs, 44 stories; half-tie credit | Direct baseline 0.591; child20 0.455 | Saved GPT-3.5 / Gemini pairwise variants 0.591–0.727 | Best observed vs direct baseline +0.136; all paired intervals include zero | [matched comparison](../hbq-hanna-balanced24-external-pairwise-20261216/README.md); direct scores, not canonical CWR |
| HANNA, six reader dimensions | 10/12 stories, seven groups; equal-group/dimension normalized MAE | 0.262319 | Compact overall 0.381944; fixed midpoint 0.185516 | −0.119625; +0.076803 | [hbq-hanna-matched10-development-v1/README.md](../hbq-hanna-matched10-development-v1/README.md) |
| HANNA, six-dimension reader composite | 2/3 matched pairs, four stories; one human tie excluded | CWR 0.50; compact 0.25 | Six saved GPT-3.5/Gemini pairwise modes 0.50–1.00 | Too few pairs for ranking | [external evaluator comparison](../hbq-hanna-external-evaluators-20261215/README.md) |
| HANNA, reader composite across prompts | 10/12 stories, 43/45 strict pairs | 0.2558 | Compact 0.3953; length 0.8023; TTR 0.4186; adjacent similarity 0.4186 | CWR − length −0.5465 | [matched text controls](../hbq-hanna-saved-text-controls-20261215/README.md) |
| HANNA, reader coherence across prompts | Same ten stories, 39/45 strict pairs | 0.2564 | Compact 0.3974; length 0.9103; TTR 0.2564; adjacent similarity 0.4872 | CWR − length −0.6538 | same |
| HANNA, same-prompt composite | Two strict pairs; one human tie excluded | 0.50 | Compact 0.25; length 0.50; TTR 0.50; adjacent similarity 0.00 | CWR − length 0 | same; too few pairs to rank methods |
| HANNA, same-prompt coherence | Two strict pairs; one human tie excluded | 0.50 | Compact 0.25; length 1.00; TTR 0.00; adjacent similarity 0.50 | CWR − length −0.50 | same; too few pairs to rank methods |
| Dryad DEV30, reader well-written mean | 27/30 common stories; Spearman | 0.0642 | Holistic 0.3483; compact 0.4180; Oregon 0.4687; TTCW14 0.1646 | -0.2841; -0.3538; -0.4045; -0.1004 | [common-27 result](../hbq-reader-reference-descriptive-v1/README.md#dryad-selected-exposed-dev30); availability-selected and inconclusive; no paired interval |
| Dryad DEV30, reader enjoyed mean | 27/30 common stories; Spearman | 0.1967 | Holistic 0.3291; compact 0.3270; Oregon 0.4430; TTCW14 0.2940 | -0.1324; -0.1303; -0.2464; -0.0974 | [common-27 result](../hbq-reader-reference-descriptive-v1/README.md#dryad-selected-exposed-dev30); availability-selected and inconclusive; no paired interval |
| Dryad, pooled reader well-written mean | 12/30 stories; Spearman | Historical Sol 0.455 | Oregon 0.480; reconstructed Grok 0.508 | −0.025; −0.053 | [hbq-dryad-matched-methods-development-v1/README.md](../hbq-dryad-matched-methods-development-v1/README.md) |
| Dryad, same 12, reader enjoyed mean | Spearman | Historical Sol 0.497 | Oregon 0.464; reconstructed Grok 0.641 | +0.033; −0.144 | same |
| Dryad, overlapping later-HBQ subset | 10 stories; well-written Spearman | Later HBQ −0.188 | Historical Sol 0.322; Oregon 0.225; reconstructed Grok 0.389 | −0.510; −0.413; −0.577 | same |
| OpenMEVA ROC, existing reader ratings | 38/50 planned pairs, five openings; equal-opening credit | 0.85556 | Direct 0.70778; word count 0.49111 | +0.14778; +0.36445 | [openmeva-roc-matched-development-v1/REPORT.md](../openmeva-roc-matched-development-v1/REPORT.md) |
| Arabic poetry, source-labeled reader A overall | 10/25 poems; 19 strict-reference pairs, two of five groups; equal-group credit | 0.950 | Direct appeal 0.894 | +0.056 | [hbq-arabic-poetry-stopped-prefix-v1/README.md](../hbq-arabic-poetry-stopped-prefix-v1/README.md) |
| Arabic poetry, reader B overall | Same stopped prefix; 18 strict-reference pairs | 0.944 | Direct appeal 0.861 | +0.083 | same |
| NarraDetect, trained student coder fields, agency | 12 excerpts; 28/90 pair-coder slots | 0.500 | Direct 0.696 | −0.196 | [On 26 slots with a peer: CWR .500, direct .731, peers .615, words .500](../hbq-narradetect-novel-pilot-v1/README.md#which-preferences-did-another-coder-support) |
| NarraDetect, event / world | 6/90 and 1/90 slots respectively | 0.500 / 1.000 | Direct 0.917 / 1.000 | −0.417 / 0.000 | [Abstention bounds on all 21 / 20 strict coder slots](../hbq-narradetect-novel-pilot-v1/README.md#how-much-can-abstentions-change-the-result) |
| Deep-speare, one poetry expert, emotion | 10/12 domain-eligible excerpts; 35 strict pairs | Image domain 0.8286 | Direct 0.8429 | −0.0143 | [domain study](../deepspeare-flat-expert-development-v1/image-domain-development-v1/README.md) |
| Deep-speare, same eligible excerpts, readability | 37 strict pairs | Image domain 0.8919 | Direct 0.7568 | +0.1351 | same |
| Sigma, reader-mean engagement | 25/25 within-prompt pairs, five groups; equal-prompt credit | Voice-pull leaf 0.46 | Two-order pairwise 0.48; direct 0.52; words 0.50 | Pairwise − direct −0.04; prompt-bootstrap [−0.28, +0.18]; screen failed | [paired engagement](../hbq-sigma-engagement-pairwise-20261216/README.md); prior references exposed |
| Sigma, reader grammar | 12 excerpts, six selected strict pairs | Mechanics 0.7500 | Direct 0.6667; word count 0.3333 | +0.0833; +0.4167 | [mechanics study](../hbq-sigma-mechanics-grammar-v1/README.md) |
| Sigma, source-labeled reviewers, coherence | 25 passages; 250 matched reviewer-pair slots | 0.512 | Direct 0.626 | −0.114 | [hbq-sigma-human-passages-v1/README.md](../hbq-sigma-human-passages-v1/README.md) |

On the selected full 30-story panel, a saved sensitivity lets both missing CWR scores take any value on the frozen numeric grid. CWR minus Oregon Spearman remains negative for both reader measures over all 3,307 coherent score orderings; this is conditional on hypothetical numeric completion and does not establish scorer attainability or change the original inconclusive disposition. [Details](../hbq-dryad-missing-score-bounds-20261217/README.md).

The same-source CoheSentia follow-up row uses a separate 32-story train-split selection after the earlier test-split analysis. The candidate was chosen on exposed results; its exact primary gain falls just below the frozen threshold. The row and its independent recount are included in index v17.

The counterfactual imagery row uses the same 12 strict reader-mean pairs as the preceding imagery comparison; it adds no independent readers or poems. Its lower tie rate did not improve agreement. Index v16 includes its linked aggregate and independent recount.

SNaC compares localization against released marks, not story-level quality or established truth. Five of 24 targets had no relevant source mark and two had an unlocatable or ambiguous relevant mark; the same 17 eligible targets are used for all three F1 scores. Whole-segment quotation is a deliberately trivial baseline. Index v16 includes the linked aggregate and independent recount.

For the TTCW matched pair row, both direct presentation orders were available for each of 22 pairs; two order reversals are treated as ties by the historical averaging rule. CWR and direct have equal aggregate credit but differ on individual pairs. The reference order comes from expert criterion means, not direct human preference votes; 28 of 36 works were available, and shared plots and assessors make pairs dependent. [Aggregate reproducer](ttcw_matched_direct.py) uses the separately retained private aggregate, rather than re-reading individual references.

### Did child20 rank stories better?

On the previously exposed Fresh96 HANNA panel, child20 reduced mean
absolute error on both historical judges. Its ranking gains were much
smaller and uncertain. These are direct prompts, not canonical CWR.
Each of 16 prompts had two stories. Comparing them on six reader
dimensions gave 96 orders, of which 14 had equal reader means.

| Judge and prompt | MAE | Correct / tied / wrong on 82 strict orders | Credit | Exact low / high | Near low / high |
|---|---:|---:|---:|---:|---:|
| Grok baseline | 1.0451 | 20 / 52 / 10 | .561 | 0 / 0 | 0 / 0 |
| Grok child20 | .7457 | 27 / 41 / 14 | .579 | 0 / 0 | 0 / 0 |
| Sol baseline | 1.3501 | 45 / 7 / 30 | .591 | 0 / 0 | 56 / 0 |
| Sol child20 | 1.1078 | 48 / 5 / 29 | .616 | 3 / 0 | 25 / 1 |
| Constant 3 | .7500 | 0 / 82 / 0 | .500 | 0 / 0 | 0 / 0 |

Child20 minus baseline credit was +.018 [−.067, +.089] on Grok and
+.024 [−.060, +.104] on Sol. MAE changes were −.299 [−.417, −.203]
and −.242 [−.361, −.141]. Against constant 3, child20 MAE changed
by −.004 [−.132, +.116] and +.358 [+.199, +.504], respectively.
These descriptive ranges use 4,000 paired resamples of 16 prompts,
keeping both stories and all dimensions together (sorted draws 100
and 3,900). Tied predictions earn half credit. Endpoints count 192
numeric scores per arm against 0 and 5, near within .5 inclusive.
Sol baseline retains one uncovered Empathy score; all other flags
were true.

Across all 96 orders, the two judges agreed strictly on 28 baseline
orders and 34 child20 orders. Opposite strict orders also increased,
from 5 to 12. Both tied on 7 and 2 respectively; only one tied on
56 and 48. This measures inter-judge agreement. Same-judge repeat
grades are unavailable. Lower error alone does not justify promotion.

[Aggregate](fresh96_rank.json) · [Reproducer](fresh96_rank.py) ·
[Original results and exposure limits](../../docs/RESULTS.md#fresh96-confirmation-the-retained-smaller-edit-holds-on-sol).
Run `python -B fresh96_rank.py SCHEDULE SOL_COLLECTOR GROK_RECONCILED_COLLECTOR`
with the three retained files. The script verifies hashes, matches frozen
payloads and reproduces all four historical MAEs. A separate join on
payload hashes reproduced the four rank partitions and reversal counts.

### Do story differences help beyond a transferred rating level?

**Neither prompt passed.** For each dimension, predicting the same
Fresh88 reader average for every Fresh96 story gave .456 MAE
[.405, .511], versus .750 for fixed 3. The paired difference was
−.294 [−.385, −.199]. The transferred average ties every comparison.
It estimates the general rating level without identifying a better story.

For each pair, shift the judge's two scores together until their
midpoint equals that earlier average, then clip to the reader scale
of 1–5. This reduced error in every row without changing any of 96
orders per row. But adding the judge's differences to the transferred
averages increased point error in every row.

| Judge / prompt | Raw MAE | Centered | Centered minus average [95%] | Centered minus swapped [95%] | Orders changed / scores clipped |
|---|---:|---:|---:|---:|---:|
| Grok parent | 1.045 | .481 | +.025 [−.016, .066] | −.063 [−.146, .010] | 0 / 0 |
| Grok child20 | .746 | .482 | +.025 [−.040, .086] | −.118 [−.232, −.022] | 0 / 1 |
| Sol parent | 1.350 | .524 | +.067 [−.007, .159] | −.068 [−.169, .026] | 0 / 2 |
| Sol child20 | 1.108 | .555 | +.099 [.006, .205] | −.073 [−.235, .073] | 0 / 4 |

Swapping exchanges the centered vectors within each prompt. Grok
child20 beat that control but did not beat the constant vector.
Mean absolute distance between judges fell from .507 to .295 for the
parent and .676 to .404 for child20. Centering forces the same midpoint;
this is not improved repeatability. A score now depends on the other
story in the pair. Do not use this as a standalone score.

Removing the entire prompt containing the uncovered Sol assessment
left 15 pairs, 77 strict reader orders and .465 MAE for the constant
vector versus .497–.577 for centered judgments. The [aggregate](fresh96-transfer.json)
includes both panels, endpoint counts, prompt omission ranges and
4,000 paired prompt resamples conditional on the earlier average.

The [design](FRESH96_TRANSFER.md) was fixed after the original results
were known. Neither candidate's payloads shared exact UTF-8 story or
prompt hashes with any of the 88 development records. Average only
the 80 generated stories, first within and then across 39 prompts.
This does not rule out related material or earlier exposure. Run
[fresh96_transfer.py](fresh96_transfer.py) with the three arguments
above plus the [Fresh88 development](../hbq-human-alignment-v3-fresh88-analysis-v1/README.md)
items.jsonl. A separate decimal calculation using payload hashes
reproduced the original, centered, swapped and constant errors.

This analysis adds no votes and does not establish native contact counts.

### How much does TTCW coverage change the comparison?

Direct judging earned .909 on the 22 shared pairs but only .750 on
the other 14. CWR has a score for just **one** of those 14 pairs.
It got that pair right. To match direct judging across all 36, CWR
would need another 9.5 points from 13 missing pairs. The shared result
does not establish parity on the full panel.

| Method | Shared points / pairs | Other observed points / pairs | Missing pairs | Possible credit over all 36 |
|---|---:|---:|---:|---:|
| CWR | 20/22 | 1/1 | 13 | .583–.944 |
| Direct, both orders | 20/22 | 10.5/14 | 0 | .847 |
| TTCW14 | 15.5/22 | 6.5/12 | 2 | .611–.667 |
| Holistic | 12/22 | 8/14 | 0 | .556 |
| Oregon | 12.5/22 | 7.5/14 | 0 | .556 |
| Compact | 11/22 | 7/14 | 0 | .500 |

Even assigning zero credit to every missing CWR pair leaves 21 points,
one above holistic and Oregon. That arithmetic does not resolve CWR
versus TTCW14 or direct, or establish a population advantage. Compact
tied all 36 pairs. Direct reversed on 2/22 shared and 1/14 other pairs;
same-order repeats were unavailable (0/24 planned in this collection).

Run `python -B ttcw_coverage.py` here to subtract the [shared counts](ttcw_matched_direct.json)
from the [initial totals](../hbq-sol-ttcw-initial-development-20261026/aggregates.json).
Other observed pairs differ by method. The bounds allow zero to one
point per missing pair, ignoring joint ranking constraints. They are
conservative coverage limits, not confidence intervals or imputed scores.

## Additional matched dimensions and source-model comparisons

The same Shared-Character twelve selected stories provide six separate reader dimensions. CWR is the same full overall score in each row; the direct arm uses the corresponding dimension. Pair credit gives tied predictions half credit and excludes tied reader means. Pairs share stories, and the overall score is not the same construct as every dimension. The [source study](../shared-character-matched-development-v1/REPORT.md) explains the selection, exposure, source, and model-context limits.

| Reader dimension | Strict / planned pairs | Reader ties | CWR | Direct | Word count | CWR − direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Clarity | 65/66 | 1 | 0.7385 | 0.7769 | 0.5846 | -0.0385 |
| Consistency | 66/66 | 0 | 0.7879 | 0.7652 | 0.5455 | +0.0227 |
| Fluency | 63/66 | 3 | 0.7460 | 0.6190 | 0.4603 | +0.1270 |
| Interestingness | 63/66 | 3 | 0.7302 | 0.6349 | 0.5556 | +0.0952 |
| Meaning | 64/66 | 2 | 0.6875 | 0.7266 | 0.5625 | -0.0391 |
| Storyness | 65/66 | 1 | 0.7077 | 0.7615 | 0.5077 | -0.0538 |

The Sigma source also contains saved model-labeled ratings on the same 25 passages and reviewer-pair slots. These labels identify dataset-supplied outputs; their exact model inputs and backend identities were not independently authenticated. Each value is equal-prompt mean credit, with a tie by either the model or reviewer receiving half credit. For each saved source model, the value in parentheses is CWR minus that model. Each row has five prompt groups and 250 dependent reviewer-pair slots; reviewer labels are not established as stable people across passages. The CWR column is a selected binary leaf, not a full rubric score. See [Sigma study and reviewer-linkage sensitivity](../hbq-sigma-human-passages-v1/README.md).

| Reader dimension | CWR leaf | Direct Sol | GPT-4o* | GPT-5.6 Terra* | Gemini 2.0 Flash* | Gemini 3.8 Flash* |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coherence | 0.512 | 0.626 | 0.620 (-0.108) | 0.626 (-0.114) | 0.592 (-0.080) | 0.600 (-0.088) |
| Grammar | 0.536 | 0.614 | 0.640 (-0.104) | 0.626 (-0.090) | 0.618 (-0.082) | 0.632 (-0.096) |
| Language use | 0.434 | 0.540 | 0.638 (-0.204) | 0.592 (-0.158) | 0.630 (-0.196) | 0.624 (-0.190) |

* Dataset-supplied model labels, not newly verified runs. Source-model rows are unavailable for engagement.

The following recovered partitions use the same 250 slots per comparison. “Tie” combines a reviewer tie **or** a model tie, and cannot identify the separate causes. The interval resamples the five prompt groups, enumerating all 3,125 ordered bootstrap samples; it is a descriptive sensitivity for these selected groups, not a population confidence claim. The same passages and reviewers recur, and the twelve comparisons are not adjusted for multiplicity. Endpoint counts and separate model-tie counts for these source models remain unavailable.

| Reader dimension | Source-model label* | Agree / either tie / oppose | CWR − model | Five-group bootstrap interval |
| --- | --- | ---: | ---: | ---: |
| Coherence | gemini-2.0-flash | 86 / 124 / 40 | -0.080 | [-0.120, -0.042] |
| Coherence | gemini-3.8-flash | 112 / 76 / 62 | -0.088 | [-0.142, -0.014] |
| Coherence | gpt-4o | 110 / 90 / 50 | -0.108 | [-0.122, -0.092] |
| Coherence | gpt-5.6-terra | 118 / 77 / 55 | -0.114 | [-0.166, -0.060] |
| Grammar | gemini-2.0-flash | 82 / 145 / 23 | -0.082 | [-0.124, -0.042] |
| Grammar | gemini-3.8-flash | 110 / 96 / 44 | -0.096 | [-0.130, -0.050] |
| Grammar | gpt-4o | 98 / 124 / 28 | -0.104 | [-0.126, -0.082] |
| Grammar | gpt-5.6-terra | 108 / 97 / 45 | -0.090 | [-0.122, -0.050] |
| Language use | gemini-2.0-flash | 90 / 135 / 25 | -0.196 | [-0.312, -0.094] |
| Language use | gemini-3.8-flash | 125 / 62 / 63 | -0.190 | [-0.240, -0.140] |
| Language use | gpt-4o | 119 / 81 / 50 | -0.204 | [-0.304, -0.128] |
| Language use | gpt-5.6-terra | 115 / 66 / 69 | -0.158 | [-0.192, -0.124] |

The [aggregate](../hbq-sigma-human-passages-v1/saved-source-model-uncertainty-v1.json) and [reproducer](../hbq-sigma-human-passages-v1/summarize_saved_source_models.py) use the retained private prompt-level analysis and already published aggregate; they do not reopen reader ratings or replay historical providers.


**ROC confidence projection, post-hoc:** on the same 48 cases per panel the pre-frozen seven-leaf confidence projection scored 0.7942 on crowd and 0.8231 in-house, against canonical 0.6505/0.7339 and original direct 0.6604/0.7865. The analysis was selected after references were opened, resolves many canonical ties and remains subject to the [same-source, scale, exposure and small-context limits](../hbq-loop-aware-coherence-roc-20261214/README.md#post-hoc-confidence-based-scoring-comparison); it does not establish calibration or a promotion.

## Prospective IDEST comprehensibility screen

A predeclared confidence-based projection of the seven-leaf CWR comprehensibility bank met the fixed practical screen on 35 of 36 planned translated micro-stories, spanning six source languages. The held 36th case was not retried. Among 85 of 90 planned within-language pairs, with no reference ties, equal-language agreement credit was **0.628** for the projection, **0.517** for the canonical seven-leaf score, **0.625** for a direct judge, and **0.600** for inverse word count. Projection minus canonical was +0.111; projection minus direct was +0.003. These meet the predeclared +0.05 and −0.03 thresholds, but do not show a reliable advantage over the direct judge. A fixed-seed case bootstrap gave descriptive 95% intervals of −0.045 to +0.261 for the first difference and −0.184 to +0.170 for the second; resampled stories and shared readers do not establish population uncertainty.

The projection and canonical scores use the **same judgments**. Canonical/projection/direct tied 81/8/52 of the 85 pairs; 34/33/19 of their 35 scores were in the top 10% of their respective scales. The gain is primarily discrimination within high scores, not removal of ceiling concentration. Spanish-language-source stories yielded 0.300 projection credit against 0.367 direct and 0.733 inverse length, illustrating heterogeneity. This assesses English-reader **comprehensibility**, not overall literary quality; confidence is not established as calibrated. Known paper examples were excluded, but other prior example, training, and historical exposure is not exhaustively known. Original held attempts remain missing. The result is a promising targeted prospective screen, not independent whole-system confirmation or a basis to promote the canonical baseline. Local replay verified the retained score surfaces and native receipts; it does not authenticate the backend or remote settlement. [Aggregate](idest_prospective_aggregate.json).

**Post-hoc absolute-scale comparison.** On the same 35 stories, map CWR from 0–100 to 0–1, retain the projection on 0–1, and map the direct 1–9 score and reader mean to 0–1. Equal-language mean absolute error was **0.192 canonical, 0.165 projection, 0.128 direct and 0.304 for a fixed 0.5 midpoint**; lower is better. Projection minus canonical was −0.0269, with a descriptive language-stratified case-bootstrap interval of −0.0331 to −0.0214. Under these mappings all three model scores were above their matched reader means. The direct judge had lower mean error than the projection in five of six languages. This comparison was chosen after the ranking results and assumes comparable scale endpoints and spacing. The projection uses confidence in a binary verdict, not an explicitly elicited reader rating, so this is not evidence that its confidence is calibrated. Reader dependence, source exposure and construct differences limit interpretation. [Aggregate](idest_absolute_scale.json); its [reproducer](idest_absolute_scale.py) uses the same retained private study directory.

With the retained private freeze and selected-reference projection, reproduce the aggregate with `python idest_prospective_reproduce.py <private-study-root> --freeze-sha256 b1d47dcbce4355b6261be8228e63bb32d7ffc32bfe8a887bba24adc92349f057 --reference-sha256 4ebfd4787696ea4f22266393c52411aca5a7adb512301f7e76312c74fb8f68e2`. Those private inputs are not published.

## Full-rubric confidence diagnostic on PsychDepth

A [12-question psychological-depth score](../psychdepth-strategy-20261223/README.md#does-focusing-on-psychological-depth-help)
averaging characterization, subtext and emotional effect reached .5837
on 110 pairs versus .5457 for CWR (difference +.0380, 95% range
−.0613 to .1263). It still trailed the existing effect domain (.6240),
adapted PDS (.6030) and words (.5943). Scoring by the weakest area put
27/51 stories at zero and tied 48/110 pairs. Neither has matched repeat
grades or independent confirmation; neither is promoted.

On [30 previously exposed Dryad stories](../hbq-dryad-sol-dev30-development-20261023/README.md#transfer-of-the-psychdepth-scoring-rules-23-december-follow-up),
the same balanced rule improved Spearman point estimates for well-written
(.342 → .396) and enjoyed (.377 → .426), with 17/435 tied pairs versus
none for full HBQ. Both paired intervals include losses. The weakest rule
put 11/30 stories at floor. This tests transfer to different reader outcomes,
not independent confirmation of psychological depth.

On a [separate three-story repeat](../hbq-p2-repeatability-pooled-20261115/README.md#do-the-focused-depth-scores-repeat),
balanced, full CWR and adapted TTCW14 preserved all three strict orders
and agreed on direction in both complete cycles. Mean absolute changes
were 2.78, 0.96 and 2.38 percentage points respectively. A single changed
answer moved one balanced score by 8.33 points. This small repeat does
not establish score stability on PsychDepth or Dryad.

[Pooling assessed answers](../psychdepth-strategy-20261223/README.md#can-one-changed-answer-erase-the-apparent-advantage)
raised PsychDepth credit to .6083 versus .6030 for PDS, .5943 for words
and .6240 for effect. All three paired difference intervals cross zero.
It tied 12/110 pairs, hit neither endpoint and retained all three ranks
on the separate short-story repeat, with 3.03 points mean absolute drift.
Both Dryad correlations were slightly lower than for balanced scoring.

A separate **post-hoc** replay tests the same uncalibrated confidence idea over the full saved CWR rubric on 51 previously analyzed PsychDepth stories. Using the existing five readers, ten premises and 110 within-premise pairs, equal-premise reader agreement was **0.5363 for the projection, 0.5457 for canonical CWR, 0.6030 for adapted PDS, and 0.5943 for word count**. The projection reversed three pair orderings and resolved no ties; its difference from canonical was −0.0093. Omitting one premise at a time gives −0.0148 to −0.0030; this descriptive range is not a confidence interval.

The replay held assessed criteria, compiled weights, coverage, hard gates and observed penalties fixed. It independently reproduced all 51 saved score surfaces. The PDS adaptation more closely matches the human instrument; the selected development panel shares stories, readers and premises and has known encoding and construct limitations. This result argues against this particular full-rubric projection on these data; it does not establish confidence calibration, independent confirmation or that all confidence-based methods fail. [Aggregate summary](psychdepth_confidence_summary.json) and [summary reproducer](psychdepth_confidence_summary.py) project the separately retained private aggregate; they do not themselves replay the original scoring inputs.

A follow-up fixed-confidence control assigns 0.9 to every assessed YES and 0.1 to every assessed NO, keeping original penalties and other scoring rules. It preserves all 110 canonical pair orderings and the same 0.5457 agreement; the individual-confidence projection reverses three pairs and scores 0.5363. Thus this particular uniform shrinkage does not explain the changed rankings on this panel. The 0.9 value is arbitrary, and unchanged penalties become relatively more influential under compression; this comparison does not establish calibrated probabilities or rule out other confidence methods. It uses the same exposed stories and readers, with no new judgments. [Aggregate](psychdepth_fixed_summary.json) and [summary reproducer](psychdepth_fixed_summary.py) use the retained private aggregate.

The later [IDEST within-source holdout](../hbq-idest-comprehensibility-holdout-20261214/README.md) met its fixed practical screen, but is not external confirmation: the projection, canonical and direct methods tie on 36, 307 and 212 of 368 strict pairs; each of projection and canonical has 64/70 scores within the top 10%. Spanish projection credit is 0.4769 versus 0.8846 for inverse length. The held cases remain excluded; confidence is not shown calibrated and the original 49-case process join remains unavailable.

The [poetry vividness pilot](../hbq-poetry-vividness-pilot-20261214/README.md) is a previously examined 11-poem development panel; its anchored and direct methods use different scales and evidence requirements. The anchored method missed its +0.05 screen. Removing each poem in turn gave anchored-minus-direct differences from −0.0778 to 0; a post-hoc poem bootstrap gave a descriptive interval of −0.1961 to +0.1200, conditional on the observed reader means. Historical whole-CWR and aesthetic-appeal results target broader constructs.

## Ties, floor/ceiling and missingness

- Near floor/ceiling means the lowest/highest 10% of each stated scale, after affine mapping to 0–100; exact endpoints are separately identified. Use the same thresholds per side. Unreported means unavailable in the cited matched aggregate, not zero.
- Dryad DEV30 common 27/30: CWR, holistic, compact, Oregon and TTCW14 have respectively 0/4/2/0/4 exact-floor and 0/4/2/0/12 near-floor scores; all have zero exact or near ceilings. They tie on 0/237/301/63/56 of 351 story pairs, respectively. Numeric availability across the full planned 30 is 28/30, 30/30, 30/30, 30/30 and 29/30. These are the same common 27 used by both correlations above; 362 reported reader rating events do not establish distinct people. Missingness is arm-dependent, and paired uncertainty is unavailable. [Source](../hbq-reader-reference-descriptive-v1/README.md#dryad-selected-exposed-dev30); [near-endpoint supplement](../hbq-reader-distributions-20261029/README.md).
- TTCW's same 28-story five-arm cohort: CWR, TTCW14, holistic, compact and Oregon all have zero exact and zero near-floor/ceiling scores, as follows from the published ranges and scales. Tied unordered case pairs are respectively 0, 60, 351, 378 and 111 out of 378; compact is constant, so its rank correlation is undefined. The 29-story holistic/Oregon correlations above have a different, explicitly matched membership. The full 36 direct comparisons use expert-mean order, not direct human preference votes.
- LudicMetrics three-cohort playability: on the same 105/120 cases, CWR and direct each use five distinct scores; exact and 10%-near ceilings are 26/105 and 12/105, with zero exact or near floors for both. LPI has zero exact and one near ceiling; word count has no fixed endpoints. Of 5,170 strict expert-mean pairs, CWR/direct/LPI/words tie on 1,736/1,430/342/19 respectively; another 290 expert-mean pairs tie. Conditional 95% story-bootstrap intervals for direct minus CWR are [+0.091, +0.209] pooled and [+0.013, +0.164] within generator, holding expert means fixed. These overlapping, same-source cohorts share experts; the last cohort failed its own within-generator screen. [Source](../ludic-three-cohort-playability-20261217/README.md).
- English poetry: on the same 11 poems, CWR has 0/11 exact or near floor, 1/11 exact ceiling and 10/11 near ceiling; direct has 0/11 at or near either endpoint on its 1–7 scale. CWR tied on 36/55 pairs, direct on 31/55. One comparator failure remains excluded. The [matched aggregate](poetry_matched_scales.json) and [reproducer](poetry_matched_scales.py) use saved predictions without opening reader ratings.
- Arabic stopped prefix: on the same ten, CWR exact floor/ceiling 0/10 and 0/10, near floor/ceiling 2/10 and 0/10; direct exact and near floor 2/10, exact and near ceiling 0/10. CWR had zero and direct ten tied case pairs. Fifteen cases, including the held case, are missing.
- StoryER WP200 pilot: on 11 completed stories, CWR has 11 distinct scores and 0/11 at or within 5% of either 0–100 endpoint; direct 1–5 quality has 2/11 at the floor and 0/11 at the ceiling, with exact and 5%-near counts equal on the discrete scale; word count has no fixed endpoints. On 47 strict reference pairs, CWR/direct/word count/mechanics-omitted CWR tie on 0/10/0/0 pairs; direct's 11/55 all-story ties shrink to 10 on the strict subset. The case remains a selected, partially exposed development sample and the source-scale transformation is unresolved. [Source](../storyer-wp200-pilot-20261216/README.md).
- OpenMEVA: on the **same 23 scored cases**, CWR has 0/23 and direct 14/23 at the exact and 10%-near floor; both have 0/23 exact and near ceilings. Among 42 within-opening pairs before reference-tie filtering, CWR and direct tie on 0 and 23 of those 42 pairs, respectively. The alignment analysis uses 38 strict-reference pairs, with CWR/direct/length ties 0/20/1. Four reference ties and eight comparisons missing a scored CWR value account for the 12 excluded planned pairs. The [matched-scale projection](openmeva_matched_scales.json) requires the retained private freeze for [reproduction](openmeva_matched_scales.py); it reads no reader reference.
- IDEST: on 251 strict pairs, the CWR module/direct/inverse-length methods tied 210/127/1 times; 23 pairs involving the held case and two reference ties are excluded. The CWR-minus-direct outer completion bound is −24.27 to −7.48 percentage points, not a confidence interval. The comparison is comprehensibility, not whole-work quality.
- Stories in the Wild, same 17 available stories: neither CWR nor direct liking has scores at an exact endpoint or within the outer 10% of its scale. Before reference filtering, among 22/25 planned within-prompt pairs CWR, direct liking and word count tie on 0, 7 and 0 pairs; the 20-pair strict-reference alignment uses a different denominator. These score scales and constructs differ, and the selected cases are development evidence. [Matched aggregate](sitw_matched_scales.json) and [reproducer](sitw_matched_scales.py) use saved predictions without opening reader ratings.
- Shared-Character: all 12 CWR overall scores are distinct and outside the outer 10% of the scale; direct interestingness has three distinct values and 25/66 all-case pairs tied. Direct interestingness has 1/12 at the exact and near floor and 0/12 at the exact and near ceiling. Across the other direct axes, exact and near floor/ceiling counts are storyness 0/5, fluency 0/0, consistency 1/4, clarity 0/3 and meaning 0/0, all out of 12. [Aggregate and reproducible projection](shared_character_matched_scales.json) ([source](shared_character_matched_scales.py)) use the saved predictions without reader ratings. Cross-condition pairs dominate the 63-pair interestingness result; within-condition credit is CWR 0.50, direct and words 0.45 each on ten strict pairs. The seven-leaf confidence heuristic assumes uncalibrated self-reported confidence is a correctness probability; it is not a promoted scoring rule.
- Deep-speare, same ten image-domain-eligible excerpts: on its 0–18 scale, the image domain has 0/10 exact or near floors and 3/10 exact and near ceilings. The direct 1–5 emotion scores have 0/10 at or near either endpoint; direct readability has 1/10 at and near its floor and 0/10 at or near its ceiling. Image/emotion/readability tie on 7/13/18 of all 45 excerpt pairs, before filtering expert ties; the alignment rows use 35 and 37 strict-expert pairs instead. The subset was chosen post hoc, image differs from both expert constructs, and one expert assessed flattened text; all 12 full CWR scores were provisional. [Matched aggregate](deepspeare_matched_scales.json) and [reproducer](deepspeare_matched_scales.py) use saved model predictions without opening expert ratings.
- PsychDepth: on 120 same-premise pairs with both predictions, PDS tied 34 times and CWR none. In the separate 51-story [dimension diagnostic](../hbq-psychdepth-author-pds-20261214/README.md#per-dimension-diagnostic), the Sol adaptation tied 105/110 pairs on engagement; CWR overall tied none but is a broader construct. Its 600/790 primary slots have missing-data completion bounds for PDS minus CWR of −0.17457 to +0.29971; these are not confidence intervals. Matched scale counts are reported below.
- English-poetry direct-minus-CWR correlation has a relaxed missing-case range of −0.119 to +1.041; this is a sensitivity range, not a confidence interval. Stories in the Wild liking CWR-minus-length changes sign when one prompt group is omitted (−0.108 to +0.175); those omissions are not independent replications.
- Sigma paired engagement: on 25 common pairs, the paired judge has three prediction ties, direct 17, CWR voice-pull 13 and words zero; one reader-mean pair ties. Both orderings agreed on 22 pairs and reversed on three. The retained 25 passages had direct scores outside the outer 10% of the 1–5 scale; the binary voice-pull leaf is not an equivalent continuous scale. [Matched result](../hbq-sigma-engagement-pairwise-20261216/README.md).
- Sigma coherence: the selected binary CWR leaf tied in 230/250 matched reviewer-pair slots; direct tied in 80/250. Direct scores on the four mapped dimensions had no values within 10% of either endpoint. A binary leaf is not a full CWR score.
- HANNA matched ten: CWR has 0/10 exact floors, 3/10 near floors and 0/10 near ceilings on 0–100; compact has 9/10 exact and near floors and 0/10 near ceilings on 1–5. Compact/CWR tie on 36/0 of all 45 pairs and 2/0 of the three same-prompt pairs. The [matched aggregate](hanna_matched_scales.json) is reproducible from the retained model outputs; no reader ratings are needed. These are different constructs and a small exposure-qualified cohort.
- Kyoto 20 historical conditions: all 20 have 12/12 scores per axis. On their native 1–7 scales, exact floor counts are 0/12 for every condition; exact ceiling counts range from 0–8/12 for enjoyment and 1–10/12 for style. Tied model pairs range from 17–39/66 and 13–46/66, respectively. CWR has 0/12 at exact 0 or 100 and 0/66 tied pairs. These are exact endpoints, not near-endpoint rates; they use different text/context conditions. [Source](../hbq-kyoto-author-reader-20261216/README.md).
- PsychDepth matched 53: CWR has 0/53 at either exact endpoint and 0/53 in either outer 10% of its 0–100 scale. The five-dimension PDS composite has 0/53 at exact endpoints, 4/53 near the 1/5 floor and 0/53 near the 5/5 ceiling; its observed range is 1.4–2.4. Among the same 120 within-premise pairs, CWR/PDS tie 0/34 times; across all 1,378 story pairs they tie 0/411 times. These are different constructs and selected, previously exposed cases. The [matched aggregate](psychdepth_matched_scales.json) can be regenerated from the retained private predictions using `python psychdepth_matched_scales.py <private-visualization-root>`; no reader ratings are opened. PDS dimension-specific floor counts range 1–38/53 and all ceiling counts are 0/53.
- LAMP: the matched comparison covers only one complete triplet; compact-minus-CWR completion bounds over five planned groups are −0.9 to +0.7, not confidence intervals. Four admitted profiles per arm (a different scope) have zero scores in either scale’s outer 10%; CWR has zero and compact three tied pairs among six.
- CoheSentia primary 49-story coherence study: canonical has 24/49 at the exact and near ceiling and 2/49 at the exact and near floor; the confidence projection has 0/49 exact endpoints, 2/49 near the floor and 23/49 near the ceiling; the direct judge has 0/49 at floor, 3/49 at the exact ceiling and 22/49 near the ceiling. The human consensus has 24/49 at its top category and 4/49 at its bottom. On 815 strict holistic pairs, canonical/projection/direct/word count tie on 93/0/10/5 pairs; 361 of 1,176 human pairs tie and are excluded. Scales differ, confidence is uncalibrated, and the prospective screen failed. [Source](../hbq-cohesentia-coherence-20261215/README.md).
- CoheSentia follow-up: on the same 32 stories, canonical has 3/32 near floor and 10/32 near ceiling (also exact endpoints); the confidence projection has 3/32 and 10/32 near the respective endpoints but none exactly at either; the 1–5 direct judge has 0/32 and 9/32 at and near the respective endpoints. Human consensus has 6/32 and 9/32 at and near its respective endpoints. These differing scales are not interchangeable calibration measures. On the 401 strict-reference pairs, canonical/projection/direct tie 15/0/76 times; another 95 reader pairs tie and are excluded. [Source and independent recount](../hbq-cohesentia-direct-tiebreak-20261215/prospective/README.md).
- Chiang–Lee: among the same 48 fragments, canonical has 13 exact and near floors and 21 exact and near ceilings; direct has no floors and 20 exact and near ceilings. The confidence projection has no exact endpoints, with 13 near floors and 21 near ceilings. Direct had no ties on any of the 24 paired comparisons; the candidate consequently changed no ordering. The 20-pair alignment excludes four teacher-mean ties. All 24 pairs compare source-labeled human and generated fragments, found post hoc. [Matched result](../hbq-chiang-lee-cohesion-20261216/README.md).
- Plot-guided primary 40-story plausibility study: canonical has 28/40 at the exact ceiling and 28/40 near it; direct has 23/40 at the exact ceiling and 23/40 near it; the confidence projection has 0/40 exact ceilings and 26/40 near its 0–1 ceiling; the five-reader mean has 10/40 at the exact 5 ceiling and 15/40 near the ceiling. All four have zero exact or near-floor cases; word count has no fixed endpoints. On 718 strict reader-mean pairs, canonical/projection/direct/source RoBERTa/words tie on 343/33/255/0/15 pairs; 62 of 780 reader-mean pairs tie and are excluded. Scales and granularity differ, and confidence is not calibrated. [Source](../hbq-plotguided-plausibility-20261215/README.md).
- Plot-guided follow-up: among 40 common cases, canonical has 3 exact floors and 21 exact ceilings on 0–100; direct has zero floors and 20 ceilings on 0–5. On 674 strict-reference pairs direct ties 165; the local tie-break resolves 114, leaves 51 equal and has zero unavailable, preserving all strict direct orders. Another 106 reader-mean pairs tie. These same-source results are not independent confirmation. [Matched report](../hbq-plotguided-local-followup-20261216/README.md).
- IDEST multilingual holdout: on the same 70/72 stories, canonical, confidence projection and direct have 0/70 near the floor and 64/70, 64/70 and 37/70 near their ceilings, respectively. On the 368 strict reader-mean pairs, their tied predictions number 307, 36 and 212. Two cases remain held and six reader ties are excluded; different bounded scales and equal-language weighting limit direct comparisons. [Source](../hbq-idest-comprehensibility-holdout-20261214/README.md).
- CLEAR literary excerpts: on 30 excerpts and 435 strict teacher-estimate pairs with no reference ties, canonical CWR and the confidence projection each have 0/30 near-floor and 28/30 near-ceiling scores; direct 1–9 comprehensibility has 0/30 near floor and 22/30 near ceiling. The aggregate does not report separate exact-ceiling counts. Canonical/projection/direct/Flesch/inverse-word count tie on 378/31/259/0/8 pairs. Teacher-estimated reading ease is not student comprehension or general literary quality, and the confidence projection failed its screen. [Source](../hbq-clear-literary-readability-20261216/README.md).
- Chaudhuri English poetry: on all 25 poems, the image-and-language score has 0/25 at the floor and 17/25 at its exact and near ceiling; direct vividness has 0/25 in either outer 10% of its scale. CWR and direct tie on 150 and 60 of the 299 strict reader-mean pairs. The published [criterion distribution](../hbq-chaudhuri-poetry-vividness-20261215/criterion-variation-v1.json) gives 0/25 near the floor: its lowest CWR score is 1,200/19 on the 0–100 scale. Reader vividness and image-and-language are distinct constructs. [Source](../hbq-chaudhuri-poetry-vividness-20261215/README.md).
- French poetry: on the same 19/20 poems, six-leaf canonical has 2/19 exact and near floors and 0/19 near ceilings; its confidence projection has 1/19 near floor and 0/19 near ceiling, and direct imagination has 0/19 near either endpoint. Their ties on the 162 strict reader-mean pairs are 30, 0 and 49 respectively. The first case is held; the reader-question mapping and multilingual construct remain qualified. [Source](../hbq-french-poetry-imagination-20261215/README.md).
- on006648 27-poem sensory-reader study: the six-leaf CWR image score has 0/27 exact and near floors and 26/27 exact and near ceilings; direct 1–7 vividness has 0/27 at or near either endpoint; sensory specificity on 0–2 has 1/27 exact and near floor and 10/27 exact and near ceiling; word count has no fixed endpoints. CWR/direct/specificity/words tie on 325/104/165/47 of 351 strict reader-mean pairs, with no reader-mean ties. These are exposed same-source development results, and the CWR subscore is not full-rubric quality. [Source](../hbq-poetry-sensory-reader-20261216/README.md).
- on006648 28-poem expansion: on the same 28 poems, the six-leaf CWR image score has 0/28 at the exact floor, 0/28 near the floor, 27/28 at the exact ceiling and 27/28 near the ceiling; direct 1–7 vividness has 0/28 at or near either endpoint, and word count has no fixed endpoints. CWR/direct/words tie on 350/104/44 of 377 strict reader-mean pairs; one reader tie excludes one of the 378 planned pairs. These are exposed same-source development results, and the image subscore is not full-rubric quality. [Source](../hbq-poetry-imagery-expansion-20261221/README.md).
- Cardillo sentence imageability: on 44 sentences scored on 1–7 scales, selective ablation and direct judgment have no exact or 10%-near-floor observations; exact ceiling counts are 3/44 and 5/44 respectively (range 2–7), and the aggregate does not report separate near-ceiling counts. Word count has no fixed endpoints (range 5–7). On 940 strict reader-mean pairs, ablation/direct/words tie on 265/246/423 pairs; six of 946 reader-mean pairs tie and are excluded. The reference uses published sentence means with unknown rater count and sharing, so this is an exploratory development diagnostic. [Aggregate and source](../cardillo-sentence-imageability-ablation-20261221/README.md).
- Other cells do not yet have consistently scoped comparable floor/ceiling and tie summaries in this table. The source reports, not a zero placeholder, remain authoritative. Baselines and later HBQ arms, overlapping cohorts, historical endpoints, source-provided methods and fixed controls must not be collapsed into one model.

## Revision utility versus generic instruction

**[Critique specificity](../storyfeedback-anchors-v1/README.md).**
Shared words distinctive to the story earned .800 versus .600 for length
on 18 strict pairs across 15 seeds, below the required 20 seeds. On
14 pairs strict on all three outcomes, distinctive words tied length
on correctness (.667) and error detection (.750). These are fixed
lexical predictions, not repeat judgments or evidence of a better edit.

**Human revision reference.** On [149 VIST-Edit development cases](../vist-revision-readers-v1/README.md),
192 of 349 matched reader comparisons tied on willingness to share.
For the 157 strict comparisons, other readers' focus, coherence and
detail scores earned .529 versus .570 for direct sharing scores and
.573 for always choosing the edit. Craft minus direct was −.041
[−.126, .040]. Including the target reader in the direct score
inflated it to .713. These are human ratings of existing edits,
not repeated grades or evidence that CWR feedback caused improvement.

[Removing one other reader](../vist-revision-readers-v1/README.md#can-one-other-reader-change-the-recommendation)
could reverse 47/162 sharing recommendations or 61/201 craft recommendations.
Requiring sharing to survive every deletion reduced drops of two or more
points from four to one but also cut gains that large from eight to six.
This checks sensitivity to panel membership, not independent repeatability.

[Adjusting for reader scoring tendencies](../vist-revision-readers-v1/README.md#should-we-adjust-for-generous-and-strict-readers)
reduced net gains per 100 opportunities by .57 for craft [−3.21, 1.81]
and 4.30 for sharing [−7.87, −.61] relative to raw scores. Sharing
panel reversals rose from 98.6 to 179.6 of 349 in expectation, even
as strict agreements rose. No new ratings or repeat grading.

When [two disjoint reader panels](../vist-revision-readers-v1/README.md#should-two-panels-have-to-agree-before-keeping-an-edit)
had to prefer the edit on craft, they avoided 19 losses but missed 26
additional gains compared with pooling four readers. Net improvement
fell by 2.00 per 100 opportunities (difference −5.79 to +1.53, 95%).
On 157 strict choices the panels were right together 37.2 times and
wrong together 34.1 times on average over splits. This is agreement
between readers, not repeat grading.

The [held-back four-story revision study](../cwr-guided-revision-gain-v6-heldout-result-v1/README.md) compares one CWR-guided revision with a revision made from the same generic instruction **without feedback** for each source. The historical generator produced both arms; blinded Sol and Grok judges scored the source and both descendants using separate non-CWR holistic and compact instruments. The 60 replayed receipts comprise four CWR feedbacks, eight revisions and 48 endpoint judgments.

| Blinded judge | Guided minus generic, holistic (1–7) | Guided minus generic, compact (1–5) |
| --- | ---: | ---: |
| Sol | +1.00 | +0.75 |
| Grok | +0.75 | 0.00 |

These are mean score-point differences across four matched sources, not human judgments; the two endpoints and scales are not pooled. The generic arm did **not** receive an independently written generic-feedback packet, so this is not the stronger matched-feedback comparison. The sample is very small, per-source directions and uncertainty are not available in the public aggregate, and the historical Grok writer also served as one judge. Sol contact cardinality remains unproven. These results do not establish general revision utility, an advantage over strong generic feedback, human preference or release readiness. The separate [P5 development study](../cwr-ai-revision-utility-p5-v1/README.md) produced both CWR and strong generic-feedback revisions. Its full twelve-root evaluation remains incomplete, but a [later-cycle analysis](../hbq-revision-utility-later-cycles-v1/README.md) reports completed blinded, tools-qualified results for one story and one poem in a clean stratum and one excerpt with a disclosed generic-execution exception. Across two dependent cycles and both pair orders, the clean roots show no consistent CWR advantage: direct choices reverse with order, and the reported HBQ, holistic and compact mean differences are zero. The exception excerpt favors CWR in direct choices but is not a clean replication. These are model judgments on three roots, not human utility or completion of the full program; edit distance alone measures wording change, not quality.

**Repeatability changes the interpretation.** In the [saved order comparisons](../hbq-revision-utility-later-cycles-v1/README.md#repeat-decisions-versus-display-order-23-december-follow-up), the clean story and poem repeated 12/12 choices at fixed order. Swapping order preserved only 6/12 winners; all six switches favored the first slot, including every CWR-versus-generic comparison. Across four scalar instruments, 20/24 clean contrasts stayed tied and four moved between strict and tied. None sustained a strict rank. Only preservation hit ceiling (11/12 clean scores); no clean scores hit floor. Neither fixed-order consistency nor avoiding endpoints establishes useful discrimination. Keep the exception excerpt separate and do not promote either feedback method on this evidence.

A separate [four-passage synthetic pilot](../hbq-synthetic-revision-utility-20261216/README.md) compared CWR-informed with strong generic critiques in fresh matched edits. Two revision pairs were byte-identical to the originals, one generic-guided revision won in both blind orders, and one case reversed with order. The predeclared three-of-four CWR-win screen failed; identical pairs were recorded as deterministic ties under an outcome-informed, pre-judgment amendment. These are same-model judgments of selected synthetic text, not human revision utility or a general ranking.

A subsequent [controlled repair sensitivity](../hbq-repair-preservation-sensitivity-20261217/README.md) found both CWR-informed and generic critiques led to model-assessed repair with protected meaning retained on 4/4 constructed defects, and both left 4/4 clean controls unchanged. It showed no CWR advantage in this small, same-model, mixed-condition sensitivity; the original strict comparison remains indeterminate (5/16 critiques admitted). It is not human revision-utility evidence.

## Repeatability and available unmatched controls

### Which repeated mistakes did another method correct?

**None consistently on these two panels.** CWR ranked four story
pairs and twelve imagery pairs against the reader order twice. No
alternative ranked any of those pairs correctly on both readings.
The higher counts of repeated successes came mainly from breaking ties.

| Panel / alternative | CWR wrong twice → right / wrong twice | CWR right twice → right / wrong twice | CWR tied twice → right / wrong twice |
|---|---:|---:|---:|
| CoheSentia confidence projection | 0 / 4 | 30 / 0 | 8 / 1 |
| CoheSentia direct | 0 / 3 | 28 / 2 | 8 / 1 |
| Imagery confidence | 0 / 12 | 65 / 0 | 356 / 219 |
| Imagery direct | 0 / 12 | 52 / 4 | 326 / 110 |
| Imagery graded | 0 / 8 | 32 / 0 | 236 / 44 |

Read each cell as two counts, not a fraction. The starting groups
contained 4, 30 and 9 story pairs and 12, 65 and 665 imagery pairs.
Unlisted outcomes include reversals and ties on either reading. For
example, graded imagery stopped repeating four CWR errors but did
not reliably correct them. Confidence retained every repeated CWR
success and error in both panels. Its additional distinctions need
separate scrutiny.

All 12 repeated imagery errors involved [one poem](../hbq-graded-imagery-41-20261223/README.md#how-many-poems-drive-the-repeated-mistakes).
Omitting it also removed 27 repeated correct orders. The three alternatives
shared 54 repeated errors, 23 involving a different single poem. Direct's
net stable lead survived every single-poem omission on this fixed panel.

These are descriptive counts on 45 strict reader pairs from 12 selected
stories and 779 from 40 rated poems. Pairs share items. See the
[story](../hbq-cohesentia-repeatability-20261215/README.md) and
[poetry](../hbq-graded-imagery-41-20261223/README.md) studies for
uncertainty on overall comparisons. The [complete tables](transitions.json)
include all six outcomes on both axes. Run [transitions.py](transitions.py)
with the private first and repeat story directories and the imagery study
directory. An independent enumeration verified every cell.

### Other repeatability comparisons

[LAMP professional preferences, historical Batch-3/5](../hbq-evidence-census-pass-c-v1/README.md#did-repeated-rankings-agree-with-professional-writers):
on 11/12 common passages and 10/12 within-triplet pairs, R391 credit
fell from .55 to .50 for Grok and .60 to .50 for Sol. Grok retained nine
strict ranks (five correct, four wrong); Sol retained seven (four correct,
three wrong). Mean absolute drift was 3.42 and 5.41 points respectively,
with no outer-tenth scores. On the same ten repeat pairs, the historical
baseline scored .30 and .50, and the scene variant .30 and .40 respectively.
R391's repeat advantage was confined to Grok and came with higher drift
there (3.42 versus 2.85). This opened profile is distinct from the
one-triplet matched compact study. No promotion follows.

At the [individual-question level](../hbq-evidence-census-pass-c-v1/README.md#when-both-judges-repeat-themselves-but-disagree),
Grok and Sol repeated 504 and 506 of their own 556 shared verdicts.
They agreed with each other on 467 first-pass and 482 repeat verdicts.
On 32 slots each repeated its answer and the two stayed in direct YES/NO
conflict. Language emphasis accounted for five of those slots. The eight
missing repeat answers are excluded, not counted as agreement.

**Does a stable score distinguish different texts?** In the historical
[P1b synthetic study](../hbq-retained-crossform-descriptive-v1/README.md),
the compact rubric gave all six poems the same score. Its three readings
of the repeated poem were identical. CWR distinguished 14 of the 15
poem pairs, but all three readings of the repeated poem differed.
These texts have no accepted quality ordering or human reference.

| Sol form and method | Initial ties / pairs | Initial exact / near ceiling | Repeat exact / near ceiling | Identical readings / 3 comparisons | Mean absolute drift, % of range |
|---|---:|---:|---:|---:|---:|
| Story · CWR | 15/45 | 0 / 8 | 0 / 3 | 3 | 0 |
| Story · holistic | 22/45 | 0 / 0 | 0 / 0 | 3 | 0 |
| Story · compact | 29/45 | 0 / 0 | 0 / 0 | 3 | 0 |
| Story · Oregon | 11/45 | 5 / 7 | 2 / 3 | 1 | 2.22 |
| Story · TTCW14 | 10/45 | 0 / 0 | 0 / 0 | 1 | 4.76 |
| Bounded segment · CWR | 1/15 | 0 / 3 | 0 / 3 | 1 | 0.36 |
| Bounded segment · holistic | 6/15 | 0 / 0 | 0 / 0 | 3 | 0 |
| Bounded segment · compact | 10/15 | 0 / 0 | 0 / 0 | 3 | 0 |
| Poem · CWR | 1/15 | 0 / 2 | 0 / 1 | 0 | 3.63 |
| Poem · holistic | 7/15 | 0 / 0 | 0 / 0 | 3 | 0 |
| Poem · compact | 15/15 | 0 / 0 | 0 / 0 | 3 | 0 |
| Poem · POEMetric quality | 10/15 | 1 / 1 | 1 / 1 | 1 | 16.67 |

Initial columns use the same 10/12 stories, 6/6 segments and 6/6 poems
within each form. Repeat columns use **one text per form**, three scores
each, and the three dependent cycle pairs. A second story lacked its
initial CWR score. All methods scored it in cycles 1 and 2: TTCW14 kept
the same strict order between the two stories, CWR went from tied to
strict, Oregon from strict to tied, and holistic and compact tied twice.
No strict order reversed. There is no within-form rank check for a single
segment or poem, or useful population interval for these sample sizes.

Near means within 5% of the scale range inclusive, differing from the
original method-specific increments. No matched score was at or near the
floor. Ranges: CWR 0–100, holistic 1–7, compact and POEMetric 1–5,
Oregon 6–36, TTCW14 0–1. Grok supplied no repeat scalars.

The separately selected direct comparisons had matching Sol winners in
both presentation orders on all 16 initial pairs. Three of four repeat
pairs had consistent selections in all three cycles, with the same winner
each time. One story pair lacked one orientation in cycle 1. No Grok
pair had three complete decisions. These pairs cannot substitute for
the scalar repeat texts.

[Aggregate](p1b-repeat.json) · Run [p1b_repeat.py](p1b_repeat.py) with
the pinned private terminal analysis JSON as its sole argument. An
independent count from score frequencies and three-reading ranges
reproduced all 12 initial tie counts, near-ceiling counts and mean drifts.

**Which draft differences survived a second reading?** In the
[QPC24 V5 comparison](../hbq-qpc24-two-pass-product-confirmation-v5-public-result-v1/README.md),
only **4 of 28** first-pass differences between the author-original and
the GPT-5.6 Pro rewrite persisted with the same answers on both readings.
The other 24 were among 32 questions where at least one draft's answer
changed. The same stability requirement retained 48 of 63 differences
between the author-original and a public control story, and 43 of 57
between the rewrite and that control. The control differs in form;
separating it does not establish sensitivity to revisions.

| Two complete passes per text, 221 questions each | Same state | Repeated YES or repeated NO | Repeated NO alone | YES ↔ NO | Assessed ↔ unassessed |
|---|---:|---:|---:|---:|---:|
| Author-original | 207 | 189–196 | 42–48 | 0–7 | 2–14 |
| GPT-5.6 Pro rewrite | 200 | 183–194 | 41–49 | 0–11 | 7–21 |
| Public control story | 214 | 195 | 3 | 3 | 4 |

For example, 19 of the control's 214 agreements were repeated
`CANNOT_ASSESS` or `NOT_APPLICABLE`. Neither counts as assessed here.
NO describes a verdict, not necessarily a defect; question polarity varies.
Ranges are possible counts given each text's two state distributions
and total agreement. The endpoints need not occur together. They are
not sampling intervals. Run [qpc24_repeat.py](qpc24_repeat.py) with
Python 3.10+ to enumerate feasible counts from the public aggregate.
The incomplete control pass remains excluded.

These are repeated four-state judgments under a historical novel bundle,
not repeated scalar scores. The [full-book V9 scores](../hbq-gray-blood-full-book-qpc24-rebaseline-v9-public-result-v1/README.md)
come from a separate protocol. Neither supplies matched human preferences
or repeat grades from a competing judge for these texts.

On [12 selected CoheSentia stories](../hbq-cohesentia-repeatability-20261215/README.md#should-shared-citations-count-only-once),
capping repeated NO citations reduced mean score drift from 4.00 to
3.50 points but changed no rankings. Capping both verdicts separately
added one reversal on a reader tie. Neither improved reader agreement.

**Chapter selection can reverse a draft comparison.** In [one six-chapter
pair](../hbq-chapter-sampling-v1/README.md), the local difference reversed
in 69/400 independently chosen three-chapter combinations versus 0/20
matched selections. The 70/30 blend always favored the rewrite despite the
opposite full chapter result. This measures sampling sensitivity with fixed
judgments; independent repeat grading and reader preference are unavailable here.
When [omitted chapters could score anywhere from 0 to 100](../hbq-chapter-sampling-v1/README.md#what-could-an-editor-tell-before-grading-the-rest),
all 922 incomplete combinations allowed either direction, and 140
had no chapter in common.

On [182 questions assessed in both drafts at both scales](../hbq-chapter-sampling-v1/README.md#does-the-disagreement-survive-matching-the-questions),
the rewrite gained eight net YES answers overall but lost 27 across
chapters. The directions still differed on core and craft alone. This
is sensitivity to scope, not same-context repeatability or human preference.

**[Event notes and retrieval](../hbq-longform-representation-supplement-v1/README.md#did-separate-searches-help-or-did-the-notes-supply-the-answer).**
At the same 600-word budget, pooling existing event descriptions located
4/5 links, versus 3/5 searching separately and 0/5 splitting the
question alone. These notes already describe the events. The result
supports tracing a proposed interpretation, not independent discovery.

**[Retrieval from two novellas](../hbq-longform-representation-supplement-v1/README.md#can-600-words-capture-a-distant-connection).**
At 600 words per question, lexical selection recovered 10/26 clues
versus 1.5 expected using the other questions from the same book.
Neither it nor discounting repeated terms (9/26) reached both ends
of any of five separated links. This tests retrieval, not grading.

**[Do citations connect both passages?](../hbq-longform-representation-supplement-v1/README.md#did-full-text-citations-reach-both-ends-of-the-dependency)**
On five first readings under exploratory CRLF admission, three pooled
rubric answers cited clues at both ends in 2/5 cases versus 4/5 for
holistic ratings. With just two citations drawn from each response
pool the common four cases gave 8.9% versus 10.0%; the gap could reverse
on omission. No strict matched comparison or human quality inference.

**[Two full novellas](../hbq-longform-representation-supplement-v1/README.md#did-the-two-novellas-receive-different-judgments).**
Both overall comparators tied at ceiling under exploratory CRLF admission.
Three of six compact dimensions and 12 of 166 matched binary rubric
answers differed. Nine of ten available distinctions persisted on a later
rereading of one book with the other held fixed. Strict admission left
14 binary pairs, all tied, and no overall ratings. No full rubric scores,
matched comparator repeats or human ordering.

**Long-form context changes what can be assessed.** On [two novellas
with six dependency cases](../hbq-longform-representation-supplement-v1/README.md#does-a-rating-mean-the-original-dependency-was-assessable),
the holistic judge rated all six matched anchored maps and four of six
summaries. HBQ abstained on all three questions in each case. All 12
matched HBQ leaf repeats on these restricted inputs were repeated
abstentions. The two numeric holistic repeats each moved one point out
of seven. The representation comparisons and repeats have different
denominators; neither tests reader alignment or whole-novel quality.

In [seven matched map comparisons](../hbq-longform-representation-supplement-v1/README.md#were-the-passages-behind-the-full-text-decisions-still-available),
the excerpts preserved every full-text citation for eight rubric
answers. All eight became abstentions. The holistic judge cited
overlapping passages on all seven matched ratings but changed two.
Strict admission retained just one rubric comparison and no holistic
comparison. Passage access alone cannot establish whole-work coverage.

In [one novella's early whole-work packets](../hbq-longform-representation-supplement-v1/README.md#did-the-same-findings-recur-on-the-full-novella),
all 56 matched verdicts repeated, but 11 were abstentions or inapplicable,
44 were YES and just one was NO. Only six had uniquely located source
quotations on both readings. Original strict admission retained 24/219
questions and no NO judgments. This incomplete bank cannot supply a score
or rank comparison.

In the [separate cycle 0 versus 2 comparison](../hbq-longform-representation-supplement-v1/README.md#did-recurring-criticisms-identify-distinct-passages),
all seven repeated NOs shared exact citations, but these represented
only four distinct spans. Of 114 repeated YES answers, 31 had located
citations on both readings and 13 shared an exact span. Historical
runtime differences limit the comparison.

The [completed HANNA six-method study](../hbq-multisample-repeatability-v1-completed-result-v1/README.md) has 11 stories, 10 prompt clusters and five repeats per method (330 cells). Within-story normalized mean absolute pairwise difference is **0.0253** for CWR, **0.0295** Cambridge, **0.0306** NAPLAN, **0.0091** each for compact and holistic, and **0.0327** Oregon; lower means less variation on each method’s own scale. All five paired 10-cluster bootstrap intervals for the difference from CWR include zero. Compact and holistic have only two distinct item means overall; stability is not accuracy. CWR’s six original-version and five later-version stories are different, so a version effect cannot be isolated. The frozen quality-band summary reports no ceiling count; matched near-floor distributions are unavailable in this aggregate. Requested model identity is not independently provider-attested.

On the same Li et al. paths, [saved GPT–human causal-link lists](../li-causal-gpt4-repeatability-20261217/README.md#comparison-with-saved-human-selections) have mean directed Jaccard **0.085 / 0.067 / 0.093**, versus **0.173 / 0.144 / 0.124** for human–human file pairs. This is not a matched CWR comparison: human lists are longer, one human file was excluded, and the three paths and repeated list pairs are dependent. A [post-hoc list-length sensitivity](../li-causal-gpt4-repeatability-20261217/README.md#list-length-sensitivity) shows shorter-list overlap of 0.353 / 0.199 / 0.265 versus 0.429 / 0.298 / 0.301 for human–human pairs; group size ratios and instructions still differ.

The authors of Li et al. released five historical GPT-4 causal-link lists for each of three related story paths. Median within-path pairwise Jaccard overlap is **0.232 / 0.137 / 0.224**; only **3 / 1 / 2** links appear in all five respective lists. This is [saved-list repeatability](../li-causal-gpt4-repeatability-20261217/README.md), not matched CWR or human agreement; the paths share material and the original calls and sampler settings were not independently authenticated.

The [same three selected short stories](../hbq-p2-repeatability-pooled-20261115/README.md) also have a matched-source TTCW14 adaptation repeat: across three cycles, CWR repeated **1,480 of 1,554 observed criterion states** (95.24%; 48 of 1,602 planned comparisons missing), while TTCW14 repeated **124 of 126 test states** (98.41%; nine complete banks). Six CWR agreements were `CANNOT_ASSESS` in both cycles. For TTCW14, seven of nine within-story score comparisons were unchanged and none of nine repeated story-pair rankings reversed or tied. The question sets, prompts and scales differ, and the comparisons reuse stories and outputs; these percentages do not establish a fair reliability ranking or human validity. [CWR source](../hbq-p2-repeatability-pooled-20261115/README.md); [TTCW adaptation source](../hbq-p2-repeatability-pooled-20261115/README-ttcw.md).

On the [selected CoheSentia repeat](../hbq-cohesentia-repeatability-20261215/README.md), the same judge and prompts repeated 77/84 criterion states across 12 stories. Of 66 story pairs, canonical scores preserved 44 strict orders, tied both times for 15 and moved from strict to tied for seven; none reversed. The confidence projection reversed two pairs and the direct judge reversed one. Six stories were selected after the first results because their canonical scores were at the ceiling, and six were below it; these are conditional repeat observations, not independent human validation or population-wide reliability.

In the historical [PsychDepth persona comparison](../hbq-psychdepth-author-pds-20261214/README.md#persona-variation-in-the-composite), differently instructed personas gave opposing strict orders on 42/110 pairs for each of two models. This is instruction sensitivity, not same-prompt repeatability. On the TTCW selected expert panel, three of 36 direct pairwise judgments reversed when order reversed; same-order repeats were not collected (0/24 planned). Separately, two complete saved CWR repeat banks agreed on 338/356 criterion states, including 15 YES/NO changes and three applicability changes. These differ in unit and cohort, and do not yield matched score or ranking repeatability for every method. See [hbq-sol-ttcw-initial-development-20261026/README.md](../hbq-sol-ttcw-initial-development-20261026/README.md) and [hbq-sol-ttcw-selected-repeats-20261026/README.md](../hbq-sol-ttcw-selected-repeats-20261026/README.md). A separate selected TTCW repeat study also found 7/7 available scalar comparator repeats and 3/3 same-orientation pair returns unchanged; those small coarse-scale samples do not establish superiority. The [selected cross-dataset matrix](../hbq-cross-dataset-evidence-matrix-v1/README.md) reports further CWR repeat and batch studies, but comparable competitor repeatability remains largely unreported.

On an exposed Storyboard preview of 46 stories with three source-reported rating streams, source DSI has Spearman 0.273 and pair credit 0.604; whitespace length has 0.764 and 0.813 on the same 953 strict-reference pairs. No CWR prediction exists for those same stories, so this is **not a CWR head-to-head**. The source column named `WordCount` actually equals decoded character length in the examined data. Source: [hbq-storyboard-exposed-controls-v1/README.md](../hbq-storyboard-exposed-controls-v1/README.md). An identified MAoSS checkpoint has no completed comparable CWR evaluation here; its identity with the published system and its matched predictions are unresolved.

**LitBench trained-verifier lead, unmatched:** The [LitBench paper](https://aclanthology.org/2026.eacl-long.362/) reports approximately 78% agreement with its 2,480 Reddit-upvote-derived test-pair labels for its Llama-8B Bradley–Terry verifier, versus 73% for its strongest tested zero-shot judge. These are the authors' reported results on their benchmark, **not a matched CWR comparison**, and upvotes are an imperfect quality proxy rather than individual expert ratings. A separately released [Llama8B Creative Writing Verifier](https://huggingface.co/SAA-Lab/Llama8B-CreativeWritingVerifier) is a candidate comparator: its card specifies raw-story scalar scoring and 4,096-token truncation. Exact identity with the paper's evaluated checkpoint has not been established here. Its published weights are about 15 GB; no local inference or CWR match has been performed. The public test-release metadata describes 2,381 complete rows, whereas the paper reports 2,480 test pairs; the enhanced-ID metadata reports 99 incomplete pairs, but exact row correspondence has not been independently joined. Source rights, presentation, existing WritingPrompts overlap and preview exposure require care, and neither the benchmark nor these model scores should be treated as unseen confirmation.

**Tree-of-Writing, unmatched:** [HoWToBench and Tree-of-Writing](https://aclanthology.org/2026.acl-long.317/) evaluate writing using a structured tree of content, format and holistic-impression scores, with task-dependent weights planned separately from the leaf judgments. The authors report 0.93 Pearson correlation with human judgments for *system-level* rankings across their Chinese writing tasks; their preliminary 17-instruction English subset reports 0.85. The Chinese result is explicitly system-level; the exact aggregation behind the English result is not established here. Neither is a matched comparison against CWR. Their study uses a human reference in its main setup, GPT-4o as the judge in the principal comparison, and instructions and genres unlike our matched panels. For MetaEditor the paper describes 221 Chinese instructions with nine model outputs each, rated by 36 trained experts; its human-rating procedure and reference-based context must be preserved in any direct comparison. The dataset card describes the references as human-written with no AI-generated reference content, whereas the paper states that 137 of 1,302 initial human references were replaced by expert-selected model outputs. Which statement applies to the current release remains unresolved. The [code and benchmark](https://github.com/ZhuoerFeng/ACL2026-Tree-of-Writing) are released, but an item-level human-label-to-output join and matched CWR/ToW scores have not been established here. A direct same-case comparison, including a reference-free condition where appropriate, is needed before ranking methods or inferring individual-story reliability. A later [bounded source check](../tow-source-review-20261216/README.md) reproduced silent score fallbacks and missing range validation with invented responses; it did not run the full evaluator or demonstrate any effect on the published results.

**CoKe specialist, unmatched:** [CoKe](https://aclanthology.org/2025.gem-1.31/) is a trained, aspect-specific story evaluator that samples keyword sequences and averages predicted scores. Its authors report stronger correlation with StoryER aspect ratings than their tested GPT-4 and other language-model baselines. Their evaluation uses story–aspect pairs with multiple annotators, while our StoryER row above uses overall ordering on a selected WP200 panel; the samples, target, metrics and methods differ. This is **not a matched comparison with CWR** or evidence that the same ordering would hold on our cases. The paper describes the best CoKe setting as averaging 100 generated keyword samples and says code and models would be released; we have not located a usable released checkpoint or matched predictions in this bounded lookup. Future comparison would require the actual model or source predictions and an appropriate same-case, same-construct reference. No judge was trained or run for this report.

**Writing-quality reward model, unmatched robustness finding:** In [Frankentext](https://aclanthology.org/2026.acl-long.1457/), the authors report that a writing-quality reward model (WQRM) assigned a mean score of 8.494 to a baseline formed by randomly stitching human-written fragments without connective text, higher than its scores for the paper's Frankentext and vanilla-generation conditions. They interpret this as a possible preference for human-like surface form over coherence. This is an author-reported metric stress test, not a matched CWR comparison or a direct human rating of every random-fragment output; the source's human studies are separate. The study's texts include extensive verbatim material from Books3, so reuse rights and an exact human-rating-to-output join would need assessment before any new grading.

## Interpretation and next gaps

The strongest adverse findings include PDS and length on the selected PsychDepth panel, direct appeal and TTR on the selected English-poetry panel, and length on WPB; the OpenMEVA and Arabic prefixes show favorable CWR point estimates under their own metrics. Sample and measurement differences prevent a global win/loss statement. Historical Grok reconstructions are not newly collected or authenticated Grok results. NarraDetect and Sigma compare related individual leaves or domains with different human constructs, and CWR's agency/event ties account for their 0.5 credits. Three of six Sigma mechanics pairs overlap the earlier Sigma panel; no cross-study independence follows. Shared stories, readers and prompts mean pair/slot totals are not independent observations. The selected matrix omits additional sources and later studies; the published [hbq-cross-dataset-evidence-matrix-v1/README.md](../hbq-cross-dataset-evidence-matrix-v1/README.md) supplies further context.

This interim table is manually transcribed from the linked published aggregates. A separate selected machine-readable index can be regenerated from the public aggregates with `python evaluation-results/competitor-interim-20261214/benchmark_index_v34.py --evaluation-root evaluation-results`; it binds source hashes, includes the earlier OpenMEVA calculation, and restores two legacy CRLF byte forms inside an isolated temporary copy when verifying the unchanged v23 and v28 predecessors. Index v5 adds exact-fraction checks of the TTCW direct-pair, prospective IDEST, absolute-scale IDEST, PsychDepth confidence and poetry-imagery comparisons. Index v6 adds the IDEST within-source holdout, both populations of the Next Chapter screen and targeted loop-aware development comparison, and the matched poetry vividness pilot. It recomputes IDEST equal-language fractions and poetry pair credits, checks published pair partitions and retained recounts, and preserves published equal-context values where the aggregate does not expose individual context counts. Index v7 additionally recomputes all six Shared-Character dimensions and includes the matched Sigma source-model comparisons with their published limitations. Index v8 adds the Sigma tie partitions and five-group paired bootstrap sensitivities. Index v9 adds the completed reserved ROC follow-up and checks it against a separate pair recount. Index v10 adds the post-hoc ROC confidence comparison and its tie-resolution recount. Index v11 adds the matched poetry imagery comparison and independently checks pair credits, ties and endpoint counts. Index v12 adds the post-hoc confidence projection on the same pairs and its independent outcome recount. These remain selected source-bound aggregates, not an independent replay of private inputs. It does not yet regenerate the full prose table or cover every source. Index v13 adds the 49-story CoheSentia alignment aggregate and the separately selected 12-story repeatability aggregate, verifying pair partitions, credits and coverage against their source-bound counts. The repeat cases are a selected subset of the 49, not additional independent cases. Index v14 adds the separately sourced Plot-guided 40-story plausibility test and checks its five-method pair partitions and correlations against an independent recount. The linked reports describe their own available reproduction procedures and private-input limits. The source-bound comparison now regenerates these selected rows and documents unavailable units and strong competitors without saved matched predictions; later versions add more completed source reports. A substantive candidate still needs a frozen test on an appropriate unused reference cohort. Do not fill held cases by resending or treat simple controls as trained systems. The imagery addition includes newly collected grading and existing reader references; no held request was retried and no candidate was promoted.

The LAMP partial summary can be regenerated from its separately retained private aggregate using `python evaluation-results/competitor-interim-20261214/lamp_partial_projection.py <private-aggregate.json>`. The projection checks the exact saved source hash and emits no stories, individual ratings or source identifiers; the source aggregate is not redistributed.

Index v15 adds the 19-case French generated-poetry imagination diagnostic, verifies all four pair partitions and correlations against an independent recount, and includes scale and missingness counts. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v15.py --evaluation-root evaluation-results`. The source question mapping is inferred and the first failed case remains missing.

Index v16 adds the same-pair counterfactual imagery comparison and the SNaC segment-localization result. It checks each published aggregate against its independent recount, preserving the imagery overlap with earlier rows and the SNaC insufficient-sample result. These remain different tasks and are not pooled into overall writing quality.

Index v17 adds the 32-story prospective CoheSentia follow-up, checks both human-reference pair partitions and credits against the independent recount, and preserves its failed primary screen and score distributions. It remains same-source evidence, not a full benchmark.

Index v18 adds the same-story CWR and TTCW14 repeat aggregates, with their distinct denominators and missingness. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v18.py --evaluation-root evaluation-results`. It verifies the two published source hashes and agreement counts; it does not replay individual judgments.

Index v19 adds all four matched Stories in the Wild reader dimensions and the post-hoc effect-domain projection, including pair partitions and group-bootstrap sensitivities. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v19.py --evaluation-root evaluation-results`. These are previously exposed development cases, and the effect score reuses full-rubric judgments; it is not a separate judge or independent confirmation.

Index v20 adds the ten-story HANNA text controls, including both across-prompt and same-prompt pair partitions, tied human references and the matched score endpoints. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v20.py --evaluation-root evaluation-results`. The same-prompt subset contains only two strict pairs; neither it nor the dependent across-prompt comparisons establish a general method ranking. The text-control aggregate reuses the existing HANNA stories and reference means, and the previously saved embedding feature is not independently re-executed.

Index v21 adds the standalone outline continuation, including the 23/24 completion, 11 eligible pairs, five common strict pairs, missingness and insufficient screen. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v21.py --evaluation-root evaluation-results`. It binds the public aggregate and verifies the common pair partitions; five shared-reader pairs are not an independent validation.

Index v22 adds the matched Chaudhuri poetry vividness comparison, including 25 poems, 299 strict pairs, score saturation and its post-exposure lexical controls. It verifies the published pair partitions and credits. This is a narrow development result, not independent confirmation.

Index v23 adds the 15-story matched external HANNA evaluator comparison and the ten-poem Porter–Machery imagery comparison. It checks their published pair partitions, denominators and external training-overlap counts. These are small, exposure-qualified comparisons; the HANNA evaluator is externally reported and is not canonical CWR. The index remains selected rather than a complete benchmark.

Index v24 adds the Chiang–Lee cohesion comparison, checking its source hash, matched pair partitions and failed development screen. All pairs compare source-labeled human and generated texts, found post hoc; see the linked report for shared-teacher and exposure limits. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v24.py --evaluation-root evaluation-results`.

Index v25 adds the same-source Plot-guided local-tie follow-up and the post-hoc Shared-Character clarity tie-break comparison. It checks the source hashes, matched pair partitions and half-tie credits. Both are development findings with shared stories and readers, not independent confirmation. The Shared-Character source is an aggregate arithmetic checker, not a replay of private inputs. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v25.py --evaluation-root evaluation-results`.

Index v26 adds the 32-story natural follow-up and its post-hoc reader-rating diagnostic. It checks the published common-pair and rating-slot partitions, credits and frozen screen. Reader ratings and pair slots are dependent; other-ratings means are not a human ceiling, and the index does not replay private records. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v26.py --evaluation-root evaluation-results`.

**Additional matched diagnostics.** On the fixed 28-work TTCW expert panel, [within-generator and rank-adjusted TTR comparisons](../hbq-ttcw-generator-lexical-20261216/README.md) show substantial group variation and do not reduce the pooled lexical result to length alone. A [post-hoc poetry tie-break analysis](../hbq-poetry-tiebreak-20261216/README.md) finds that combining the CWR image score and direct vividness lowers pair ties but scores below direct alone on both previously used panels. These are small, exposed development analyses, not independent confirmation.

Index v27 adds both published Ludic playability comparisons, preserving their separate samples, missingness, distributions, tie partitions and failed screens. It checks the public aggregates, not private records or provider identity. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v27.py --evaluation-root evaluation-results`.

**New development diagnostics.** In the [Ludic within-generator recount](../hbq-ludic-generator-sensitivity-20261216/README.md), confidence trails canonical on 107 strict same-generator pairs despite a pooled lead. A [synthetic sensory-specificity study](../hbq-sensory-specificity-20261216/README.md) passed its six-pair directional screen, but does not establish human alignment.

Index v28 adds the Kyoto comparison of 20 published model conditions and the held-out-item reader-imagery comparison, including the direct-versus-length diagnostic. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v28.py --evaluation-root evaluation-results`. It checks the published aggregates and pair accounting, not private ratings or historical provider calls. Kyoto uses the same 12 story identities but differing source text and context across conditions; the 27-poem imagery study shares a previously studied source and potentially its readers. These are qualified development comparisons, not an independent leaderboard or confirmation.

Index v29 adds the CLEAR scalar and two-order pairwise studies, the tabletop playability pairwise study, and the individual-reader imagery comparison. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v29.py --evaluation-root evaluation-results`. It checks the public aggregate counts, missingness and half-tie credits; it does not re-run model judgments or independently verify private inputs. CLEAR uses teacher-estimated reading ease, playability reuses previously examined expert means, and the imagery peer comparator aggregates many reader ratings.

Index v30 adds the pooled Ludic and individual-expert views. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v30.py --evaluation-root evaluation-results`. On the 62 matched cases, CWR and direct near-ceiling rates were 16/62 and 9/62 respectively; both had zero near-floor, using the source reports’ 10% threshold. The 1,104 expert slots exclude 321 individual-reference ties; model tie counts and missingness remain in the linked aggregates. These views reuse earlier cases and their expert pool, and peer averages use multiple other ratings: they are not independent confirmation or a human ceiling. The script checks public aggregate pair partitions and pooled credits; equal-expert averages and intervals depend on private inputs and are not independently reproduced by the index.

Index v31 adds the 43-case remaining-item playability comparison, the 105-case three-cohort aggregate and the corresponding individual-expert sensitivity. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v31.py --evaluation-root evaluation-results`. These overlap the earlier Ludic rows and each other; they are not additional independent samples. The script checks public pair and slot partitions, source hashes and reconciliation with the earlier expert view. Equal-expert averages, uncertainty intervals, private inputs and native calls are not independently authenticated by the public index. The final cohort failed its frozen same-generator screen.

Index v32 adds the retrospective IDEST and CLEAR direct-first tie-breaks and their simple controls. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v32.py --evaluation-root evaluation-results`. It checks public source hashes, pair partitions and control contrasts against the earlier tie-break aggregates. These reuse the same cases and are not additional samples; private inputs, bootstrap draws and native calls are not authenticated by this index.

Index v33 adds the aggregate-only 28-poem on006648 imagery expansion, its pre-specified confidence secondary projection and the 44-sentence Cardillo selective-ablation study. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v33.py --evaluation-root evaluation-results`. It checks source hashes, matched item and pair partitions, half-tie credits, contrasts, screen flags and bootstrap bucket accounting. The poetry follow-up reuses the previously exposed source and reader pool; Cardillo uses published group-level sentence means with unknown rater sharing. Neither is independent confirmation, a full-rubric result or a change to canonical scoring. To keep historical v23 and v28 pins untouched, v33 verifies its predecessor chain in an isolated copy where only those two legacy CRLF-pinned JSON files are restored to CRLF bytes.

Index v34 adds the StoryER WP200 pilot aggregates: 11 of 12 planned stories, 47 strict reference pairs and eight reference-tied pairs. Run `python evaluation-results/competitor-interim-20261214/benchmark_index_v34.py --evaluation-root evaluation-results`. It checks the three public source hashes, half-tie credits and observed credit differences, reconciles each method's strict-correct and prediction-tie counts across all three pairwise comparisons, and recomputes the direct 1-5 endpoint, near-endpoint and tie counts from the published score counts. The pilot is a post-hoc development sample using author-file reference ordering with case 32 missing; it is not independent confirmation, and the mechanics-omitted pair credit and zero predicted-tie count reported in the study README are not derivable from these three aggregates.
