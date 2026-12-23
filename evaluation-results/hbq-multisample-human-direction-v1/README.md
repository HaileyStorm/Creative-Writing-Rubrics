# Historical human-reference scalar directions

## Does the PsychDepth score transfer?

**Do not adopt either focused rule as a general score.** On the later
five stories, balanced and pooled depth earned .300 versus full CWR's
.230. Neither made a single correct strict choice in 50 comparisons.
Both turned 11 incorrect and four correct CWR orders into ties. The
other 20 incorrect orders and 15 ties persisted. The apparent gain
survives omitting any one prompt (+.033 to +.133), yet it comes entirely
from tying. All 40 strict orders retained across readings were wrong.

On the original six, both scored .753 versus .793 (difference −.100 to
+.010 across prompt omissions). They repaired five strict mistakes and
introduced one, but tied 23 previously correct and nine previously wrong
orders. Only 57 of 150 repeat comparisons kept a correct strict order,
versus 101 for full CWR. See the [matched table](../competitor-interim-20261214/README.md#human-alignment-repeatability-and-saturation)
for endpoints, drift, effect-only scores and five independent comparator
arms. Different stories and rubric versions prevent a version comparison.

These [12 questions](../psychdepth-strategy-20261223/README.md#does-focusing-on-psychological-depth-help)
cover characterization, subtext and emotional effect. Pooling divides
YES by all assessed answers; balancing averages the three within-area
fractions. Original: 67 YES, 290 NO, three inapplicable; later: 26 YES,
274 NO. Every area was assessable. The effect comparison uses its full
observed domain score divided by nominal points. Matching question IDs
does not establish identical wording across versions.

Run `python -B depth_transfer.py SOURCE_ROOT FROZEN_CONTRACT` with the
same inputs as the stage analysis. All 55 CWR reports passed the original
run-tree, gate and final-score checks. A separate recount from saved
answers reproduced credit and stable, reversed and tied counts.
[Aggregate and omission ranges](depth-transfer.json). These are
projections of five grades, not new calls or a new reader panel.
HANNA's overall human aggregate is not a psychological-depth instrument.

## Stability of the original grades

The [matched competitor table](../competitor-interim-20261214/README.md#human-alignment-repeatability-and-saturation)
shows five separate gradings per method on the same stories. The later CWR
cohort had 58 stable strict orders in 100 comparisons: six consistent with
the human aggregate and 52 opposed. Across the five passes it earned .230
reader credit. Compact and holistic each earned .500 by always tying. A
stable output can therefore hide both directional errors and a lack of
discrimination.

Use the [aggregate](rank-stability.json) to compare methods within each
cohort. For each story pair, compare the signs of the two score differences
at each of the ten unordered pairs of repeat indices. Count the same strict
direction, reversal, persistent tie, and each direction of tie change. A
strict order counts as correct both times only when it matches the human
direction. Reported drift averages absolute within-story score differences
over ten repeat pairs, as a percentage of the declared score range.
Endpoint counts use all five scores, not their mean.

As a sensitivity, the crossed calculation chooses two different repeat
indices independently for each story, using all 20 × 20 ordered choices per
story pair. This removes dependence on matching repeat indices across
stories. Later CWR strict stability changes from 58.0% to 56.8%; NAPLAN
changes from 76.0% to 77.2%. These are alternative uses of the same
judgments, not new observations.

Ranges omit one of six original or four later prompt clusters at a time,
using the same omission across methods. They are sensitivity ranges, not
confidence intervals. An independent count using the number of agreeing,
opposing and tied passes per pair reproduced the transition totals. The
story-weighted drift matched the [six published overall values](../hbq-multisample-repeatability-v1-completed-result-v1/README.md).
The two cohorts differ in stories and CWR versions; only one pair shares
a prompt. These estimates do not isolate a version effect or reauthenticate
the judge's runtime.

With the same private roots as below, run
`python -B rank_stability.py SOURCE_ROOT FROZEN_CONTRACT NEW_OUTPUT.json`.
The [reproducer](rank_stability.py) checks the earlier reader and profile
before using their pinned scalar and human-reference projections.

## Does agreement on two readings predict a useful third?

**Do not treat agreement as permission to recommend a ranking.** On the
later five stories, 312 of 348 CWR orders displayed after two readings
survived a third. Of those 312, **288 still opposed the human aggregate**.
This is not just one unstable pair. Of ten distinct story pairs, four
were wrong on all five grades and none was right on all five. Seven
pairs ever passed the agreement rule: six in the wrong direction and
one in the right direction.

| Cohort and method | Shown / planned | Human match | Third preserves | Both | Both using first gap | Difference in both, omit one prompt |
|---|---:|---:|---:|---:|---:|---:|
| Original 6 · CWR | 690/900 | .878 | .861 | .791 | .725 | +.022 to +.117 |
| Compact and holistic, each | 300/900 | 1 | 1 | 1 | 1 | 0 to 0¹ |
| Cambridge | 744/900 | 1 | .952 | .952 | .920 | +.018 to +.053 |
| NAPLAN | 816/900 | .912 | .963 | .890 | .865 | +.009 to +.039 |
| Oregon | 816/900 | 1 | .985 | .985 | .971 | 0 to +.023 |
| Later 5 · CWR | 348/600 | .103 | .897 | .069 | .069 | 0 to 0 |
| Compact and holistic, each | 0/600 | — | — | — | — | — |
| Cambridge | 402/600 | .716 | .806 | .627 | .605 | −.049 to +.071 |
| NAPLAN | 456/600 | .697 | .908 | .671 | .632 | 0 to +.085 |
| Oregon | 282/600 | .319 | .851 | .213 | .233 | −.091 to −.007 |

¹ One of six prompt omissions left no displayed compact or holistic orders.
The later cohort's constant scores never produced a strict order. On later
CWR the human match rate ranged from 0 to .333 when omitting a prompt,
even though the difference between the two selection rules stayed zero.

Each cohort uses all 60 ordered triples of distinct indices from five saved
grades. For each story pair, show the first order only when the second
agrees strictly. “Both” means the order agrees with the human aggregate
**and** the third reading preserves it strictly. A third-reading tie fails
that test. Rates condition on shown orders, so compare coverage too.
The 900 and 600 opportunities reuse 15 and ten pairs; they are not new
grades or independent observations.

The alternative keeps the same number of pairs for each triple, ranked
by absolute gap on the first reading alone. It splits the last tied gap
proportionally without consulting the third reading or the human reference.
This comparison borrows the display count from the agreement rule; it does
not give a threshold usable on a new story. On the original stories CWR
gained .066 in joint success over that alternative; the advantage vanished
on the later stories. Version and story membership changed together.
The omission ranges are paired sensitivity checks, not confidence intervals.

[Full counts and ranges](third-grade.json) · run
`python -B third_grade.py SOURCE_ROOT FROZEN_CONTRACT` with the same
private inputs as above. Counts are exact fraction strings; omitted keys
are zero. A separate recount using first-gap ranks and the distribution
of the remaining three grades matched both rules in every row.

## Did penalties cause the persistent errors?

**All four later pairs that were wrong on every reading were already
wrong before penalties.** They share one story. Removing that story leaves
zero unanimously wrong final pairs; removing any other leaves three.
Only one of the four pairs shares a prompt. This concentration limits what
the result says about the rubric beyond these items.

| Cohort and stage | Correct / wrong / tied | Reader credit | Nonpositive scores | Correct twice / wrong twice | Reversed / tied twice / one tie |
|---|---:|---:|---:|---:|---:|
| Original 6 · base | 48 / 27 / 0 | .640 | 0/30 | 85 / 43 | 22 / 0 / 0 |
| After penalties, before floor | 60 / 15 / 0 | .800 | 4/30 | 104 / 14 | 32 / 0 / 0 |
| Recorded final | 59 / 15 / 1 | .793 | 4/30 | 101 / 14 | 31 / 0 / 4 |
| Later 5 · base | 8 / 42 / 0 | .160 | 0/25 | 12 / 80 | 8 / 0 / 0 |
| After penalties, before floor | 7 / 43 / 0 | .140 | 15/25 | 9 / 81 | 10 / 0 / 0 |
| Recorded final | 4 / 31 / 15 | .230 | 15/25 | 6 / 52 | 4 / 22 / 16 |

On the later stories, clipping negative values to zero hid **12 wrong
orders and three correct ones**. It fixed none. The resulting ties earn
half credit and account for the entire .090 increase from net to final.
On the earlier stories the penalties themselves corrected 14 orders and
spoiled two. Removing penalties or lowering the floor would not address
the main later error and could discard useful distinctions elsewhere.

On the four selected later pairs × five readings, the story preferred
by readers received fewer points **20/20 times** in each of task,
character, movement, language, effect, freshness and mechanics. Setting
favored it 11 times, opposed it six times and tied three times. Holistic
points opposed it four times and otherwise tied. The discrepancy therefore
spans several domains. This does not identify a particular faulty question.

On those same 20 comparisons, NAPLAN had 16 correct / 2 wrong / 2 tied,
Cambridge 14 / 3 / 3, Oregon 6 / 10 / 4, and compact and holistic each
0 / 0 / 20. Selection on CWR failures favors alternatives; use the full
cohorts above for method comparisons. The cohorts have only six and four
prompt groups, and different rubric versions and stories.

[Aggregate](score-stages.json) · run
`python -B score_stages.py SOURCE_ROOT FROZEN_CONTRACT`. This requires
all 55 original run directories at their committed paths. The script
rechecks their tree and manifest hashes and matches every recorded final
to the consolidated scores. All are scored with valid gate status. Net
uses printed base minus printed deduction, not a new official score.
Rounding discrepancies were at most .0001; no net value or comparison
was close enough to change sign. The transition keys give base/net/final
directions relative to readers (1 correct, −1 wrong, 0 tied). An independent
count by sign frequencies reproduced all six repeat partitions and the
stage transitions. No native replay or new grading was performed.

## Did the same readers prefer the other story?

**On two of the four persistent disagreements, yes.** Restricting each
pair to people recorded as rating both stories preserved two reference
directions, reversed one and tied one. The six shared-reader comparisons
on those pairs split three against CWR, two for it and one tie. They came
from only three worker IDs. The original result describes disagreement
with the published aggregate, not four unanimous reader preferences.

Two checks answer different questions. Omitting each of seven worker IDs
globally, including omissions that leave a pair unchanged, retained the
aggregate direction in 26 of 28 checks. Restricting to common readers
instead holds the rater mix constant within a pair but leaves only
one shared reader on two pairs and two on the others. With all three
ratings per story, mean coherence, surprise and complexity each opposed
the model on all four pairs. No single dimension explains the difference.

| Method | Original 6: aggregate / common mean / individual | Later 5: aggregate / common mean / individual |
|---|---:|---:|
| CWR | .793 / .713 / .658 | .256 / .367 / .400 |
| Cambridge | .927 / .793 / .735 | .622 / .644 / .546 |
| Compact and holistic, each | .667 / .667 / .654 | .500 / .500 / .500 |
| NAPLAN | .873 / .740 / .677 | .600 / .622 / .531 |
| Oregon | .953 / .820 / .762 | .411 / .522 / .485 |

The first two numbers in each cell compare **the same pairs**.
Of 15 original pairs, 13 maintained their direction and two reversed.
Of ten later pairs, eight maintained direction, one reversed and one
tied. Excluding that tie from both calculations gives 75 and 45 grade
comparisons. This is why later aggregate CWR credit here differs from
.230 on all ten pairs. Matching readers reduces the later CWR shortfall
but leaves it below half credit. Compact and holistic tied every later
comparison, so their .500 does not represent discrimination.

For the third number, each worker who rated both stories supplies a
direction from their two six-axis means. One of 27 original and two of
15 later worker–pair comparisons tied. The 26 and 13 strict directions
give 130 and 65 comparisons across five grades. This weights observations,
not workers, equally. These are derived directions, not explicit preference
ballots. Four distinct worker IDs contribute within each cohort; repeated
IDs, stories and prompts make the comparisons dependent. Replacing the
aggregate after seeing errors would not be a valid confirmation test.

[Recount](shared-readers.json) · run
`python -B shared_readers.py SOURCE_ROOT FROZEN_CONTRACT SELECTED_ANNOTATIONS`.
The last file is the pinned private projection from the
[annotator analysis](../hbq-historical-annotator-sensitivity-v1/README.md).
Its 33 rows reproduce all eleven original means. In direction tables,
1 preserves the original human direction, −1 reverses it and 0 ties it.
A separate join by worker ID using integer sums on a retained copy
reproduced all 54 method/reference rows and the omission counts.

## Which competitor components helped on persistent errors?

**One reader-direction change reversed several apparent explanations.**
On the three later CWR errors with a strict common-reader direction,
the same 15 model comparisons give the counts below. Two story pairs
kept their reference direction and one reversed. The fourth error tied
on the common-reader mean and is excluded from both columns.

| Method | Original mean: right / tie / wrong | Shared-reader mean: right / tie / wrong |
|---|---:|---:|
| CWR | 0 / 0 / 15 | 5 / 0 / 10 |
| Cambridge | 10 / 3 / 2 | 11 / 3 / 1 |
| NAPLAN | 11 / 2 / 2 | 12 / 2 / 1 |
| Oregon | 4 / 3 / 8 | 9 / 3 / 3 |

For each component, compare the complete competitor total with the
same total minus that component. The table gives **net credit points
gained by including it** across those 15 comparisons. A tie earns
half a point. Terms are not additive: several components can each
decide the same near-tie. This is an arithmetic diagnostic of already
graded stories, not a fresh evaluation without the component.

| Selected component | Original mean | Shared-reader mean |
|---|---:|---:|
| NAPLAN spelling, vocabulary (each) | +1 | −1 |
| NAPLAN audience, cohesion (each) | −2 | +2 |
| NAPLAN ideas | −1 | +1 |
| Cambridge style and accuracy | −.5 | +1.5 |
| Cambridge content and structure | 0 | 0 |
| Oregon ideas and content | +2.5 | +2.5 |

A large score gap need not decide the ranking. NAPLAN spelling supplied
a net 25 raw points toward the shared-reader direction but cost one
credit point: its helpful margins were redundant with other components.
On the remaining six later pairs outside the four CWR errors, NAPLAN
got 14 right, two tied and 14 wrong against the original aggregate;
Cambridge got 15, three and 12. Selecting persistent CWR errors favors
competitors, and the four errors share one story. These results do not
justify telling a writer to prioritize spelling over cohesion, or the
reverse. No edits were judged.

[All components and cohorts](component-gaps.json) · run
`python -B component_gaps.py SOURCE_ROOT FROZEN_CONTRACT SELECTED_ANNOTATIONS`
with the inputs above. This checks 165 competitor run trees and component
sums against five grades per method per story, alongside the 55 CWR
reports. `points` sums signed raw score differences toward the reference;
`gain_units` and `loss_units` count half-credit units. `errors` and
`rest` partition the original later panel. `matched_errors` and
`shared_errors` use identical pairs with different reader membership.
The original cohort has no persistent CWR errors. Independent sums
excluding each component reproduced every gain and loss; shared-reader
totals matched the earlier analysis.

## Does averaging two grades help?

Each comparison uses two means of two separate grades of the same stories,
with no shared grade between the means. The original six stories give 225
order comparisons per method; the later five give 150. “Correct” and “wrong”
require a strict order in both means. The final two counts split persistent
ties from a tie in just one mean.

| Cohort / method | Reader credit, single → mean | Drift, single → mean | Correct twice | Wrong twice | Reversed | Both tied / one tied |
|---|---:|---:|---:|---:|---:|---:|
| Original · CWR | .793 → .800 | 2.65 → 1.98 | 166 | 31 | 28 | 0 / 0 |
| Compact | .667 → .667 | 1.67 → 1.67 | 75 | 0 | 0 | 150 / 0 |
| Holistic | .667 → .667 | 1.67 → 1.11 | 75 | 0 | 0 | 150 / 0 |
| Cambridge | .927 → .947 | 2.92 → 2.17 | 198 | 0 | 16 | 1 / 10 |
| NAPLAN | .873 → .870 | 3.05 → 2.36 | 184 | 18 | 20 | 0 / 3 |
| Oregon | .953 → .953 | 2.89 → 2.44 | 210 | 0 | 0 | 3 / 12 |
| Later · CWR | .230 → .190 | 2.38 → 1.86 | 9 | 90 | 6 | 21 / 24 |
| Compact and holistic, each | .500 → .500 | 0 → 0 | 0 | 0 | 0 | 150 / 0 |
| Cambridge | .640 → .635 | 3.00 → 2.37 | 84 | 47 | 10 | 0 / 9 |
| NAPLAN | .640 → .625 | 3.06 → 2.27 | 81 | 47 | 13 | 0 / 9 |
| Oregon | .420 → .390 | 3.73 → 3.07 | 22 | 48 | 43 | 5 / 32 |

For later CWR the 8-point gain in strict stability was entirely an increase
in repeatedly wrong orders. Its exact floor share declined from 15/25 to
26/50; its near-floor share stayed at 80%. Dropping one prompt cluster at
a time gave a change in reader credit of −.067 to −.033, versus −.030 to
+.060 in the original cohort. No competitor improved reader credit on the
later cohort. This does not support paying for a second grade as a general
alignment remedy. There are too few independent prompts to establish a
population effect.

For every method, take all ten two-position means of the five saved scores
using exact arithmetic and the same positions across stories. Compare
each mean against the reference (half credit for a tie). For drift and
order stability, take all 15 unordered ways to choose two disjoint pairs of
positions. One grade is left out each time. Drift is the mean absolute
difference as a percentage of the native range. An independent enumeration
of all 120 ordered allocations per story pair reproduced the results. These
allocations reuse the same saved grades; they are not additional trials.

[Aggregate including endpoints and omission ranges](two-pass.json) ·
[Reproducer](two_pass.py). Run `python -B two_pass.py SOURCE_ROOT FROZEN_CONTRACT NEW_OUTPUT.json`
with the same private inputs as above. The [earlier subset study](../hbq-multisample-repeat-aggregation-v1/README.md)
describes agreement with humans for different subset sizes; this analysis
compares the stability of two estimates built from disjoint subsets.

## Historical direction analysis

This retrospective secondary diagnostic uses the completed, already-opened
HANNA development repeat panel. It adds correct/reversed direction accounting
to the existing rank association, repeat variation and model-tie diagnostics.
The profile is frozen before this diagnostic runs, after the original data
collection; it is not a precollection preregistration. One provider-free execution
completed all72rows and900derived comparisons. An independent readback checked
every row, all360prompt-cluster omissions and their sensitivity ranges.

The five-repeat means give these counts against the retained human aggregate:

| Arm | Original6: correct / reversed / model-tied | Later5: correct / reversed / model-tied |
| --- | ---: | ---: |
| HBQ |12 /3 /0|1 /8 /1|
| Compact |5 /0 /10|0 /0 /10|
| Holistic |5 /0 /10|0 /0 /10|
| Cambridge |15 /0 /0|6 /3 /1|
| NAPLAN |14 /1 /0|7 /3 /0|
| Oregon |14 /1 /0|2 /7 /1|

All15original and10later human-aggregate pairs have strict saved directions.
The later compact/holistic means therefore provide zero usable directions, while
the later HBQ mean reverses eight reference directions. These finite-panel
findings distinguish compression from reversed ordering. They do not identify
a general quality winner, establish a causal rubric-version effect, or supply
unused confirmation. Only one later pair shares an originating prompt; none do
in the original cohort. All repetition views and sensitivity ranges remain in
the private aggregate report, SHA256
`f73b1dfa9f94bc352dfbb3a29aae8262f108cb0250cf6d93ebbdad2dbea8e73f`.

The original six-item and later five-item HBQ cohorts remain separate. Identical
cohort membership applies to all six arms, with all 15/10 unordered item pairs
retained. Five repetition views and one five-repeat-mean view produce 72 rows
and 900 derived pair comparisons. These comparisons are not new votes. No
outcome-based pair filtering, pooled primary HBQ estimate or version-effect
claim is made.

Every pair uses a stable lexical ordering of its fixed private item identities.
The three-by-three table records the signs of left-minus-right human and model
scores. Correct and reversed directions require a strict human aggregate
direction and a strict model direction. A model tie on a strict-reference pair
is retained separately. Human-aggregate ties are split into model ties and model
directions; they never count as correct or establish human indifference.

Correct/wrong rates divide by all strict-reference pairs, including model ties.
Directional coverage is reported both on strict-reference pairs and on all
planned pairs. Every denominator and missing count is explicit. Zero-denominator
rates are null. Same-origin-prompt and across-origin-prompt tables remain separate;
the full cohorts contain zero and one same-prompt pairs respectively.

The human reference is the existing published `human_overall` composite: six
dimension means, each from three HANNA ratings. This is a scalar-order proxy,
not observed human pairwise preference ballots. Most comparisons cross prompts.
The historical compact/holistic speculative-fiction applicability mismatch
remains a limitation; this diagnostic does not repair it or identify a quality
winner. Items and HBQ versions differ jointly across cohorts.

Leave-one-prompt-cluster-out sensitivity omits the same cluster from every arm
within each cohort. Each omission retains all remaining pairs, recalculates
denominators and reports rate ranges and undefined cases. Public omission
ordinals share a fixed opaque prompt-hash order across arms. These are sensitivity
ranges, not confidence intervals. Pairs share items/prompts; no pair bootstrap or
independent-pair inference is performed. Repetition indices are logical schedule
strata, not independently sampled human judges.

The pinned floor helper supplies the existing scalar preflight and Decimal/
Fraction arithmetic. Its floor calculation, original scoring and native replay
are not run. The additional lexical projection reads only item/prompt bindings
and human aggregates, checks agreement across all arms and against the pinned
frozen sample aggregate, and skips prose, responses, raw ratings, quality bands
and cutpoints. Input bytes are rechecked before exclusively creating the output.
The report contains aggregate counts and commitments, without private item IDs,
scores, human targets, prompt hashes or absolute locators. Saved native/source
claims are inherited, not freshly qualified. Historical tool-disabled declarations
do not certify past tool removal, provider identity or contact cardinality.

Owning-controller execution, after source review:

```powershell
.venv\Scripts\python.exe -B evaluation-results\hbq-multisample-human-direction-v1\analyze.py `
  --source-root <pinned-consolidated-source-directory> `
  --frozen-contract <pinned-original-frozen-run-contract.json> `
  --output-root <fresh-owned-directory-outside-repository-and-inputs>
```

The command validates exact source/profile commitments and complete geometry;
missing or inconsistent inputs fail closed. It writes create-only report,
implementation/profile snapshots and a terminal receipt with fsync/readback.
No provider call, new label, raw response decode, native replay, promotion or
unused-confirmation claim is made.
