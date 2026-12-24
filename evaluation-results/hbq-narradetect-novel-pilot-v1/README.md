# NarraDetect: a novel-excerpt development comparison

Twelve selected passages, six contemporary and six nineteenth-century, were assessed with three selected CWR leaves and a direct Sol/high rating for agency, event and world. After all 12 original runs completed, the prediction freeze replayed the saved CWR checkpoints and native receipts and the direct native receipts. Only then were the selected existing coder ratings interpreted. The source CSV had previously been parsed transiently during staging, including rating fields, without interpreting those fields; the paper's aggregate findings were already exposed.

For each dimension the analysis plans 90 within-genre pair/coder slots: 15 passage pairs per genre times three coder fields. On the **same evaluable slots** for both new methods, it awards one point for agreement with a coder's direction, half for a model tie and zero for opposition. Coder ties, missing or unsure reference values, direct unsure values and unavailable CWR states are excluded in that order. The resulting counts and mean credits are:

| Dimension | Evaluable slots | CWR mean credit | Direct mean credit | CWR ties |
| --- | ---: | ---: | ---: | ---: |
| Agency | 28 | 0.500 | 0.696 | 28 |
| Event | 6 | 0.500 | 0.917 | 6 |
| World | 1 | 1.000 | 1.000 | 0 |

The CWR agency leaf was YES for all 12 passages; the event leaf was YES for eight and CANNOT_ASSESS for four. Thus its half-credit results on those common pairs reflect ties, not affirmative agreement. The world estimate has only one evaluable slot. The `aggregate.json` includes all planned denominators, per-genre exclusions, coder-field and model-state distributions, and a separately labeled overall comparison of source-provided model vectors; the latter has only three common evaluable slots and lacks independently verified item-level provider receipts.

These are selected development passages and dependent comparisons: coders and passages recur across slots. CWR craft leaves and the source's narrativity dimensions are related but not equivalent constructs; this is not a general writing-quality ranking, independent confirmation, whole-novel evaluation or evidence for promoting a candidate. The source identifies three trained undergraduate literature students; their coder fields are retained as supplied, not newly recruited labels. See the [NarraDetect paper](https://aclanthology.org/2025.wnu-1.1/) and its dataset for the original task and provenance.

No passage text, individual reference ratings or case identifiers are published here. To reproduce the aggregate, run `python recount.py <private-study-directory> --freeze-sha256 b43c765dbe65aeafd1d3d8be3ef917bd0441926943c237c218318106ba62c5ba`. The recount requires the private frozen predictions, request plan and pinned source CSV; it parses complete CSV rows transiently, checks selected source-text hashes and prints aggregates only. It does not itself establish original process joins, provider authenticity, source independence or the coder provenance. The original analysis source has SHA-256 `d43e4a9fa82916809d8c8c57ed6162190ba971af7a78a5c07d3a319dd0068bbf`; the published recount changes its input location and output handling only.


## What the criteria measure

The source codebook describes agency in terms of foregrounded, coherent experiencing agents; the selected CWR characterization leaf asks whether character is revealed through behavior and related evidence. The source event dimension concerns recognizable temporal relationships, including nonchronological sequences and gaps; the selected CWR leaf asks whether major events arise from prior conditions or choices. The source world dimension concerns an inhabitable, coherent setting, which can be sparsely described; the selected CWR leaf asks whether sensory presence is selective rather than an inventory. These are meaningful differences in the questions, not merely differences in scale.

The direct arm used close versions of the source's three short rating statements and five-point response labels, but did not include the codebook's full explanatory guidance. Because the direct and CWR arms differ in both wording and response scale, the observed difference cannot isolate either factor. All-YES responses and pairwise ties demonstrate limited discrimination by these particular binary leaves on this sample; they do not establish a failure of the full CWR rubric or an underlying absence of narrative quality. An independent agent reviewed the source definitions against the three leaves without seeing individual passages or ratings. Its interpretation is a source comparison, not a human annotation or a replacement for prospective testing.

## Which preferences did another coder support?

**One coder supplied all six matched event preferences.** Each time,
the other available coders tied. Conversely, four event pairs had two
coders independently ranking the passages the same way. Direct matched
all four orders, while CWR lacked an assessed order on every one.
Restricting to complete comparisons therefore removed every event
pair with corroboration. This does not identify how CWR would have
ranked the missing cases.

For each strict coder preference, compare the other available coders'
mean rating difference on the same two excerpts, excluding the target
coder. Require each contributing peer to have usable ratings for both
passages. A peer tie earns half credit, as does a model tie.

| Dimension | Strict slots | With a peer | With peer and both methods | Target coder contributions | Peer right / tied / wrong | CWR | Direct | Words |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| Agency | 28 | 26 | 26 | 12 + 14 | 8 / 16 / 2 | .500 | .731 | .500 |
| Event | 21 | 20 | 6 | 6 | 0 / 6 / 0 | .500 | .917 | .500 |
| World | 20 | 16 | 1 | 1 | 0 / 1 / 0 | 1.000 | 1.000 | .000 |

The last five columns use only the shared slots. Words ranks longer
passages first using whitespace counts. Requiring *both* other coders
to supply usable ratings leaves 20, 3 and 0 shared slots respectively.
Peer ties do not mean active opposition: among 30 within-genre pairs per
dimension, only one agency pair and no event or world pair received
opposing strict human orders.

On the four agency pairs with corroboration, direct ranked three
correctly and tied one; CWR tied all four. On world, only one
corroborated pair had a direct score on both sides. Direct tied it
and CWR was unavailable. These checks select on human agreement and
count distinct pairs, not independent replications. The small sample
does not establish model superiority over humans or isolate the effect
of criterion wording. Matched repeat judgments are unavailable.

[Aggregate with leave-one-passage ranges](peers.json) · Run
`python -B peers.py PRIVATE_STUDY_DIRECTORY` with the same inputs as
the bounds analysis. The [script](peers.py) uses only the 12 already
opened passages. Ranges omit each represented passage and all its
comparisons in turn; they do not quantify population uncertainty.

## How much can abstentions change the result?

**Event is the clearest difference.** Among all 21 within-genre
comparisons where a coder gave a strict event ranking, the direct
question got 17 right, tied once and abstained on three. The CWR
causality question tied six times and left 15 unresolved. Even the
least favorable completion for direct beats the most favorable for
CWR by .071 on this panel. Leaving out one coder can shrink that
minimum to zero. These are sensitivity bounds, not confidence intervals.

| Dimension | Strict coder slots / 90 | CWR scored | Direct scored | CWR credit bounds | Direct credit bounds | Direct minus CWR | Binary direct minus CWR |
|---|---:|---:|---:|---:|---:|---:|---:|
| Agency | 28 | 28 | 28 | .500 | .696 | +.196 | .000 |
| Event | 21 | 6 | 18 | .429–.810 | .881–.976 | +.071 to +.548 | .000 to +.452 |
| World | 20 | 8 | 5 | .300–.575 | .350–.800 | −.225 to +.500 | −.075 to +.450 |

The original common comparison above has just **one** world slot.
The direction can change once all 20 strict coder slots count.
For agency the direct ratings were all 4 or 5. Collapsing 4–5 to
high and 1–2 to low turns all 28 orders into ties. For event, the
same collapse removes the guaranteed strict advantage. This demonstrates
information lost by coarsening those ratings. It does not show what a
judge asked a binary question would answer.

Keep every observed score fixed, including ties. For this hypothetical
exercise only, give each CANNOT_ASSESS passage either NO or YES, and
each direct unsure (3) any of 1, 2, 4 or 5. Enumerate assignments per
dimension and genre, using **one value per passage** across all its
coders and comparisons. Distinct genres share no pairs, so their minimum
and maximum totals add. A matching order earns one point and a tie half.
Divide by all strict coder slots; subtract opposite extremes for the gap.
Human ties and missing or unsure human ratings remain excluded. No saved
judgment is replaced. No matched repeat grades are available.

Run `python -B bounds.py PRIVATE_STUDY_DIRECTORY` for the
[aggregate and leave-one-coder ranges](bounds.json). The
[reproducer](bounds.py) verifies the original common results first.
A separate joint enumeration across both genres reproduced all bounds.
The 12 excerpts were selected and already exposed. The ranges do not
cover sampling uncertainty, differing constructs or new readers.

## Is a binary answer the limiting factor?

**Not by itself.** On the 18 event comparisons with usable direct
ratings, the direct score earned .972. A single binary question could
at best equal it on these excerpts, even with access to the coder
ratings. But filling every CWR abstention optimally while retaining its
eight assessed YES answers could reach only .778. Matching direct would
require changing at least three of those eight answers as well.
Changing the scale or filling coverage gaps alone is not an established
remedy. The event and causality questions also ask different things.

| All strict coder slots | Best keeping assessed CWR answers | Best binary | Best 3 levels | Best 4 levels | Unrestricted | Minimum assessed changes to best binary |
|---|---:|---:|---:|---:|---:|---:|
| Agency (28) | .500 | .857 | .946 | .964 | .964 | 6 / 12 |
| Event (21) | .810 | .952 | 1 | 1 | 1 | 2 / 8 |
| World (20) | .575 | .925 | 1 | 1 | 1 | 3 / 7 |

The table includes strict coder slots even when direct was unsure.
Restricting instead to the slots with usable direct scores changes
the possible rankings, especially for world:

| Direct available | Observed direct | Best keeping assessed CWR answers | Best binary | Fewest assessed changes to match or beat direct |
|---|---:|---:|---:|---:|
| Agency (28) | .696 | .500 | .857 | 2 |
| Event (18) | .972 | .778 | .972 | 3 |
| World (5) | .800 | .800 | 1 | 0 |

These are **hindsight upper bounds**, not model results, proposed
labels or revised grades. Each assignment gives one score per passage
shared by every comparison and coder. A correct order earns one point
and a tie half. For each genre's six passages, enumerate all assignments
to two, three and four ordered levels. For unrestricted scores check all
720 strict orders: breaking a tie at random preserves its expected credit,
so some strict order does at least as well. Sum the two genre optima
because there are no cross-genre pairs. For the binary change counts,
only switching an existing YES or NO costs a change. Unassessed passages
are free to take either value. No optimizing assignments are retained.

Run `python -B resolution.py PRIVATE_STUDY_DIRECTORY` with the original
pilot inputs for [the aggregate](resolution.json). A separate calculation
over ordered partitions and all 4,096 joint binary assignments verified
the [enumeration](resolution.py). The limits are exact only for the
observed comparisons. They do not quantify sampling uncertainty,
repeatability or performance on other works.

## Availability sensitivity

The common comparison excludes pair/coder slots where either selected CWR state is unavailable. A post-hoc direct-only sensitivity examines those slots when the coder gives a strict usable direction and the direct arm is not unsure. Agency adds no slots. Event adds 12 slots, all agreeing with the coder direction, beyond the six common slots. World adds four slots: two agree and two are ties, beyond one common slot. The underlying passage/coder slots are dependent, and the direct-only rows are not a matched comparison with CWR or evidence of causation. The questions and scales also differ, as described above.

`availability.json` contains aggregate counts only. Reproduce it with `python availability_recount.py <private-study-directory>`; this checks the original plan, prediction freeze, source bytes, selected text identities and published common counts. It parses the original CSV transiently and interprets only the same previously opened selected coder ratings. No passages, individual ratings or case identifiers are published here.
