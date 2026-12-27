# Long-form representation access: retained descriptive comparisons

## Did separate searches help, or did the notes supply the answer?

**The notes helped locate passages. Searching separately did not beat
pooling them.** Using the existing event descriptions together recovered
both ends of four of five proposed links in 600 words per question.
Reserving a block for each description recovered three. Neither method
found a complete link from the question alone. Do not advance separate
searches under the [frozen rule](EVENTS.md).

| Query material | Pooled | Separate | Separate in reverse order | Pooled, shifted | Separate, shifted | Reverse, shifted |
|---|---:|---:|---:|---:|---:|---:|
| Question only | 10 / 0 | 9 / 0 | 9 / 0 | 9 / 0 | 9 / 0 | 9 / 0 |
| Event notes | 17 / 4 | 17 / 3 | 18 / 4 | 16 / 3 | 17 / 3 | 18 / 4 |
| Notes without matching phrases | 16 / 3 | 13 / 2 | 15 / 4 | 16 / 3 | 14 / 3 | 15 / 4 |

Cells show **individual clues / complete links**, out of 26 and five.
The two primary note rankings each recovered 17 clues and all clues in
two of six cases. Counting clues alone concealed the lost connection.
Separate minus pooled link coverage was −20 percentage points (−25 to
0 omitting one separated case), both with and without the phrase mask.
On the grid shifted by 75 words, both gaps were zero. Reversing the
order of notes could change the result; it was not the primary rule.

The mask removed 68 of 303 words across 21 assertions because they
occurred in matching three-word sequences. On the primary grid, substituting
other cases' notes from the same book recovered 1.5 clues on average
across the six cases and no links for either unmasked rule. This
control changes which events the notes describe. It does not eliminate
the advantage of knowing the events in advance.

The notes were prepared with access to the works. They can help a
reviewer trace a proposed account to the text, but using them to test
whether a judge independently discovered that account would give the
judge part of the answer. No new grading or human references. These
two exposed books do not establish performance on unseen manuscripts.

Run [events.py](events.py) with the retained `judging-frozen-001`
directory for the [full counts and controls](events.json). A second
implementation reproduced all 36 method and control rows across both
grids. The question-only pooled selections matched the earlier blocks.

## Can 600 words capture a distant connection?

**No tested ranking recovered both ends of even one of five links.**
All five were reachable within four 150-word blocks. Selecting blocks
by the question recovered ten individual clues, far more than using
another question from the same book. But the hits clustered on one
side. Discounting repeated terms lost a clue and failed the
[frozen screen](RETRIEVAL.md). Do not use it as a substitute for
full-text review.

| Selection rule | Clues / 26 | Clues with grid shifted 75 words / 26 |
|---|---:|---:|
| Opening 600 words of the grid | 0 | 0 |
| Four evenly spaced blocks | 1 | 2 |
| Uniform draw, expected | 0.444 | 0.469 |
| Question terms, weighted by rarity | 10 | 9 |
| Same ranking using other questions | 1.5 | 0.5 |
| Discount terms in previously chosen blocks | 9 | 8 |
| Same discount using other questions | 1.5 | 1 |

Each case received four blocks. Wrong-question counts average the two
other queries per book. Every deterministic selector missed at least
one clue in every case. All two-region rate differences remained zero
on every omission. A uniform draw was expected to cover both ends in
0.004 of five cases on either grid. The six-case clue count also
includes one continuous exchange. Two clues straddled block boundaries
on the primary grid and one on the shifted grid. The grid or four-block
limit made full recovery impossible for three cases, then one.

**After seeing the misses**, we looked further down the plain lexical
ranking. The five smallest prefixes reaching both ends had 15, 19, 33,
37 and 62 blocks (2,250–9,300 words). Even favorable tie-breaking
required at least 15. On the shifted grid the counts were 17, 21, 30,
33 and 38. These lists are sorted separately. A second exploratory
check exempted capitalized query terms after the first from the discount.
It recovered the lost clue on each grid, matching plain lexical coverage
without finding a complete link. A next test should search separately
for each event rather than treating the question as one list of words.

Run [retrieval.py](retrieval.py) with the retained `judging-frozen-001`
directory for [aggregate results](retrieval.json). The selector used
the narrative and case question only. A separate tokenization and
ranking check reproduced all lexical selections; enumerating subsets
of clue-bearing blocks reproduced the uniform expectations. This
post-exposure test of proposed source locations measures neither human
alignment nor the quality of an answer. No new grading or reader data.

The retained two-novella pilot includes matched comparisons of raw full text,
anchored maps and summaries. In the observed HBQ pairs, raw-context YES/NO answers
became CANNOT_ASSESS with either restricted representation. This measures access
and abstention sensitivity; it does not establish which answer was correct.

**Most full-text comparisons depend on how quote line endings are handled.**
The original strict rule left just one full-text HBQ case-cycle and no
full-text holistic ratings. The table below uses the later CRLF policy.
See [the admission sensitivity](#how-much-depends-on-quote-matching) for both.

This supplement copies six existing Sol comparison summaries into
[`aggregate.json`](aggregate.json). It performs no new scoring or scientific
replay. It supplements the separate
[retained cross-form synthesis](../hbq-retained-crossform-descriptive-v1/README.md)
and the one-novella repeatability experiment; these have different denominators.

The design has six dependent cases from two novellas and three planned cycles.
Each representation contrast therefore plans 18 case-cycle pairs, or 54 HBQ leaf
pairs. Those pairs are not independent works. Cycle 0 covers all six Sol cases in
each representation and both diagnostic arms; cycle 1 is partial and cycle 2 is
untouched. All 108 planned Grok diagnostic positions are not supplied.

| Left → right representation | HBQ observed/planned leaf pairs | Saved native-state transitions | Holistic observed/planned pairs | Saved mean right-minus-left | Saved mean absolute difference |
| --- | ---: | --- | ---: | ---: | ---: |
| Raw → anchored map | 21/54 | 4 NO and 17 YES → CANNOT_ASSESS | 7/18 | −0.285714 | 0.285714 |
| Raw → summary | 18/54 | 3 NO and 15 YES → CANNOT_ASSESS | 4/18 | −0.25 | 0.75 |
| Anchored map → summary | 21/54 | 21 CANNOT_ASSESS → CANNOT_ASSESS | 4/18 | −0.25 | 0.75 |

HBQ native-state agreement is respectively 0, 0 and 1; saved kappa is 0, 0 and
undefined. Agreement between two abstentions does not establish successful
dependency discrimination. Saved holistic exact agreement is 5/7, 1/4 and 1/4.
Means and differences describe native ordinal rating codes, not calibrated utility.
The JSON preserves the original full-precision values, nulls and missing counts.

Uneven assessed availability, dependent case-cycle observations, model familiarity
and post-prefix exploratory grounding limit interpretation. There is no established
human validity, causal superiority, literary correctness or complete whole-work
HBQ/comparator comparison. Logical inventory positions do not establish physical
provider-contact totals. No confidence interval or candidate promotion follows.

The retained source is identified by SHA-256
`46fd41ccc1028d48052216f353aa8305ee15a6d0d42925c67ef3290b8b9a0317`
and 279,465 bytes. The public aggregate contains its commitment and saved summary
fields; private source paths, case/profile identifiers, text and raw judgments are
excluded.

## Does a rating mean the original dependency was assessable?

On the same restricted inputs, the holistic judge gave **10 ratings in
12 matched cases** where all three HBQ questions returned CANNOT_ASSESS.
The ten ratings included quotes located in the supplied map or summary.
A quote can establish what the shorter representation says without
establishing what the original work does. The arms ask different questions;
this is neither an error count nor evidence that abstaining is better.

| Input | Both arms / 18 planned | All three assessed + rated | All three abstain + rated | Both abstain | HBQ only / holistic only / neither |
|---|---:|---:|---:|---:|---:|
| Raw full, projected | 7 | 7 | 0 | 0 | 0 / 1 / 10 |
| Anchored map | 6 | 0 | 6 | 0 | 3 / 1 / 8 |
| Summary | 6 | 0 | 4 | 2 | 1 / 3 / 8 |

The map and summary counts hold under both admission rules. Strict
matching leaves zero raw pairs, one HBQ-only slot and 17 with neither
arm. Matching requires the same work, case, cycle, available-source hash
and task-context hash. The six map and six summary comparisons cover
the same six dependent cases, not twelve independent works.

**Within-representation repeats** tell a different story. Of 18 planned
cycle pairs per input per arm, only one full-text HBQ pair matched after
projection. Two YES and one NO repeated. All nine map and three summary
matched leaf pairs repeated an abstention. For holistic ratings, both
full-text repeats were unchanged, the single map and single numeric
summary repeat each moved one point on the 1–7 scale, and two more
summary pairs abstained twice. No raw repeats survive strict admission.
These sparse comparisons cannot estimate population reliability.

[Cross-arm counts and repeats](cross-arm.json) ·
`python -B cross_arm.py GROUNDING_CAPACITY_PREFIX` uses the same private
inputs as the admission check. The quote indicator counts a rating only
when its certificate has quotes and all are located exclusively in the
available representation. It overlaps the rating counts. An independent
byte-offset check matched all 97 certified quotes across the 20 scored
holistic responses, including those without an HBQ counterpart.

## Did the two novellas receive different judgments?

Both holistic ratings hit 7/7 and both compact overall ratings hit
5/5. The compact dimensions differed on three of six comparisons:
two 4 versus 5, one 5 versus 4. The other three tied at 5. Even
though both overall scales saturated, individual questions still
distinguished the books. There is no human ordering to decide which
differences were useful. Neither full rubric bank was complete.

| Cycle 0, full text | Available / 219 by work | Matched | Both binary | YES in both | NO in both | Opposite |
|---|---:|---:|---:|---:|---:|---:|
| Original strict | 104 / 43 | 16 | 14 | 14 | 0 | 0 |
| Including CRLF projections | 203 / 203 | 195 | 166 | 152 | 2 | 12 |
| Projected, excluding reordered packet | 195 / 195 | 187 | 158 | 146 | 2 | 10 |

None of the four overall ratings passed original strict admission.
Of 195 matched projected questions, another 15 were inapplicable twice
and eight unassessable twice. Six had different states involving
applicability. Eight questions were present only for each respective
book and eight absent from both. Packet 22 returned its last question
first on both books. All eight IDs were unique and the original and
projected verdicts agreed. The main comparison joins by ID; the last
row drops that entire packet from both books.

### Did the differences persist when one book was reread?

Hold the second book's initial answers fixed. For the first book's
early repeat, 48 projected questions were available across all three
readings. Of 37 binary throughout, one distinguished the books twice
and 36 tied twice. Under strict admission just eight matched and seven
were binary, all ties.

For the separate later repeat, 139 projected questions matched and
121 were binary throughout. Nine distinctions persisted, one became
a tie and 111 tied twice. None appeared or reversed. The later runtime
and transport differed. Neither repeat covers the second book or the
overall comparators. Do not pool the two checks or count unchanged
answers on the fixed side as evidence of repeatability.

Run [discrimination.py](discrimination.py) with `GROUNDING_CAPACITY_PREFIX
RETAINED_COPY` for the [counts](discrimination.json). It checks the
historical packet bindings and reuses the saved tail comparison below.
A separate join from original verdicts reproduced all three cross-book
tables. These are dependent questions on just two works, not a whole-book
score or population estimate.

## Did the same findings recur on the full novella?

Every matched verdict repeated in the early Sol packets for one novella,
but the overlap covers only **56 of 219** historical questions. Just one
of the 56 was a NO. It had a uniquely located quotation from the novella
only on the first reading. Repeating the decision did not reproduce that
kind of support for revision.

| Cycle 0 vs 1, same work | Packets / 28 | Matched / 219 | YES twice | NO twice | Cannot assess twice | Inapplicable twice | Confidence changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original strict | 3 | 24 | 19 | 0 | 3 | 2 | 11 |
| Including CRLF projections | 7 | 56 | 44 | 1 | 9 | 2 | 24 |

The second row includes the first. Confidence moved by a mean absolute
.0077 on the 0–1 scale (maximum .08) in the larger set. The 163 missing
comparisons comprise 147 untouched repeats in this snapshot, eight with
a rejected first packet and accepted repeat, and eight with a rejected
first packet and unresolved repeat. Missing judgments are not abstentions.

Only six of 56 had a uniquely located source quote on both readings, all
YES. One shared an exact span, another overlapped, and four cited disjoint
text. Three had a quote only on the first reading, six only on the second,
and 41 on neither. Under strict admission just one pair had such quotes,
with an identical span. Any shared source byte counts as overlap. A summary
or reference can still be useful without a literal quote; different passages
can support the same decision. These counts do not establish correctness.

The [recount](prefix-repeat.json) uses whole-work packets, distinct from
the dependency cases above and the [cycle 2 tail](../hbq-sol-longform-saved-state-contrast-20261029/README.md).
Run `python -B prefix_repeat.py GROUNDING_CAPACITY_PREFIX`. The script checks
matching request conditions including prompt, schema, compiled questions
and source commitments, separate attempt identities and unchanged projected
verdicts. A separate question-ID join and direct byte search of the novella
reproduced state totals, confidence change counts and quote coverage under
both rules. These are historical records, not native revalidation. One
incomplete bank provides no score, ranking, human comparison or estimate
of reliability across novels. Do not combine cycles to fill gaps.

## Did recurring criticisms identify distinct passages?

**Seven recurring NOs, four distinct shared passages.** In the
[later comparison](../hbq-sol-longform-saved-state-contrast-20261029/README.md)
of cycles 0 and 2 on the same novella, all seven questions marked NO
twice cited an identical source span on both readings. One span recurred
under three questions, another under two, and two under one each.
Inspect the four passages alongside the seven questions. A single passage
can raise several issues; the counts establish neither seven defects nor
four necessary edits.

| Repeated state | Questions | Exact shared span | Overlap only | Separate | First only | Later only | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|
| NO | 7 | 7 | 0 | 0 | 0 | 0 | 0 |
| YES | 114 | 13 | 3 | 15 | 19 | 13 | 51 |

These 121 repeated assessed decisions are part of 139 matched questions
from 18 of 20 selected packets. Ten repeated NOT_APPLICABLE and one
repeated CANNOT_ASSESS had no uniquely located work citation. Seven
decisions changed. The 16 unmatched questions stay missing. Of 31
repeated YES decisions with citations on both sides, 13 shared an exact
span. Different passages can support the same decision. No NO/YES pair
of different questions in either matched reading shared half the union
of two located spans. This does not rule out revision tradeoffs.

Run `python -B tail_evidence.py RETAINED_COPY CAPACITY_PREFIX NARRATIVE`
for the [aggregate](tail-evidence.json). The script checks the pinned
historical join, saved projections and exact source bytes. It excludes
context citations and nonunique locations. Any shared byte counts as
overlap; an exact match takes precedence. An independent literal search
and byte-set comparison reproduced the four shared spans and cross-question
link counts. These are existing CRLF-policy projections across different
historical runtime conditions. Do not pool with the early packets, infer
whole-work quality or treat the result as a controlled repeat.

## How much depends on quote matching?

The original rule required exact evidence. The later exploratory policy
also accepted a quote when a source CRLF had become a newline or one ASCII
space and the original span could be recovered without conflicting matches.
Recounting the two policies on the same saved requests showed that this
change affected the full-text arm disproportionately.

| Representation | HBQ requests, strict → projected | Holistic requests, strict → projected |
|---|---:|---:|
| Full text | 1 → 7 | 0 → 8 |
| Anchored map | 9 → 9 | 7 → 7 |
| Summary | 7 → 7 | 9 → 9 |

Each cell has 18 planned requests. The six additional HBQ and eight
additional holistic requests were originally rejected. A separate full-text
HBQ failure remains unadmitted. No request was resent. All 47 accepted
diagnostic responses under the later rule retained their original criterion
states or holistic rating, including abstention. The change is in what
can be compared, not how the judge scored the material.

| Comparison | HBQ leaf pairs, strict → projected, of 54 | Holistic rating pairs, strict → projected, of 18 |
|---|---:|---:|
| Full text → anchored map | 3 → 21 | 0 → 7 |
| Full text → summary | 3 → 18 | 0 → 4 |
| Anchored map → summary | 21 → 21 | 4 → 4 |

Both strict full-text comparisons reuse the same three YES judgments.
Each became CANNOT_ASSESS in the shorter representation. The apparent loss
of assessability has the same direction under strict matching, but only
one case-cycle supports it. Every observed full-text NO in these comparisons
and every full-text holistic contrast depends on projection. Seven map and
summary holistic responses were paired, but only four pairs had two ratings.
Missing ratings are not ties or zeros.

[Recount](admission.json) · [Analyzer](admission.py). With the original
private capacity-prefix directory, run
`python -B admission.py GROUNDING_CAPACITY_PREFIX NEW_OUTPUT.json`.
The script checks the profile, inventory, ledger and report hashes, compares
original and projected decisions, and reproduces all six saved comparisons.
It does not revalidate native sessions or replace either admission policy.

## Were the passages behind the full-text decisions still available?

**Sometimes all cited passages survived, but the question went
unanswered.** On the seven matched full-text and anchored-map HBQ
case-cycles admitted under the exploratory CRLF policy, the excerpts
contained 23 of 38 full-text citations. All 21 criterion decisions
became CANNOT_ASSESS, including eight for which every cited passage
remained in the excerpts.

| Original citations inside map excerpts | Full-text YES | Full-text NO | Map abstentions citing overlapping text |
|---|---:|---:|---:|
| All | 7 | 1 | 2 definite |
| Some | 5 | 3 | 2 definite, 3 possible |
| None | 2 | 0 | 0 |
| No original quote | 3 | 0 | — |

A map judgment can quote a passage and still lack enough context to
assess a dependency across the novella. Conversely, an original quote
does not list everything the judge used. Neither abstention nor
citation overlap establishes whether the full-text judgment was sound.
**Do not treat a map that contains every cited passage as equivalent
to full-text evaluation.**

The holistic comparison had seven matched ratings. Excerpts retained
24 of 35 original citations. All seven map ratings cited overlapping
source text. The one rating with every original passage available
stayed unchanged. Of six with partial access, four stayed unchanged
and two moved. The 35 map citations included 27 located only inside
excerpts and eight with locations both inside and outside them.

For summaries, no full-text quotation occurred verbatim: 0/33 for
six matched HBQ packets and 0/20 for the four holistic pairs with
two numeric ratings. Of eight matched holistic responses, four lacked
a numeric comparison. Three of the four comparable ratings changed.
A summary can paraphrase an event without preserving its wording.

Under **strict** admission only one full-text HBQ packet matched each
shorter form. Its one original quote survived in the map, with no
overlapping citation on abstention, and was absent from the summary.
The other two YES answers had no original quote. There were no strict
full-text holistic comparisons. The larger counts are sensitive to
admission and do not replace this result.

### Did full-text citations reach both ends of the dependency?

**Only one of 15 individual rubric answers cited proposed clues in
both separated passages.** For seven of the 15 answers every cited
span was available in the excerpts, but only one of those seven
reached both ends. Thus retaining every quotation is a weak test of
whether a shorter context can support a long-range judgment.

Use only the first reading on each case, not the partial repeat.
All 26 proposed anchors across the six cases were present in their
source windows. Merge touching windows. Five cases then have two
separated regions. Exclude the single continuous exchange about Quint.
For example, the earlier will and its later replacement occupy
different regions. A hit requires at least half of the shorter span
to overlap in source characters, using the same threshold for an
anchor or a region. These are proposed locations, not an exhaustive
set of acceptable evidence.

| Full-text evidence | Three rubric answers pooled | Holistic rating |
|---|---:|---:|
| Distinct cited spans across five cases | 26 | 25 |
| Both regions reached | 2/5 | 4/5 |
| Anchors in both regions reached | 2/5 | 4/5 |
| Both anchor groups reached on the common four cases | 2/4 | 3/4 |
| Two-quote coverage of regions, common four | 9.8% | 12.5% |
| Two-quote coverage of anchors, common four | 8.9% | 10.0% |

The last rows average within-case probabilities of reaching both
ends when drawing two distinct cited positions without replacement.
Enumerate every pair, then give each case equal weight. One rubric
packet cited only one distinct span; keep it in the five-case results.
On the common four, the anchor gap (rubric minus holistic) was −1.1
percentage points, ranging from −4.3 to +1.9 when omitting one case.
These are dependent cases from two works. Subsampling citations does
not simulate a new grading instruction or show which judgment is right.

All these comparisons use the exploratory CRLF policy. Strict admission
retained just the one-span rubric packet and no holistic ratings, so
no strict matched contrast was possible. For future work ask for a
specific earlier clue, later consequence and their relation, allowing
an explicit missing link. More quotes alone need not supply that link.

Run [bridge.py](bridge.py) with the same prefix argument as below for
the [aggregate](bridge.json). A separate direct search for each quote
and a count of cross-region combinations verified the two-quote gaps
and the one-of-seven result.

### How access was measured

Match work, dependency case, cycle and arm; each contrast planned
18 case-cycles. Count citations as occurrences, not distinct evidence.
For maps, require the entire original character span inside one
source-addressed excerpt, verified against the narrative. Agent
annotations do not count. For summaries search the complete supplied
representation for the exact source string. Neither check normalizes
whitespace after recovering the original quote.

For the same question or holistic rating, require at least half the
shorter quotation's characters to overlap in original source positions.
A definite match requires one map quote whose every certified location
meets that rule against retained citations. A possible match has only
some qualifying locations. Using any positive overlap gave the same
counts. A separate recount located excerpt strings directly in the
narratives and matched the retained and overlapping citation totals.

Run `python -B access.py GROUNDING_CAPACITY_PREFIX` with the retained
sibling `judging-frozen-001` directory. [Reproducer](access.py) ·
[Aggregate](access.json). Two novellas, six dependent cases, incomplete
repeats, no human targets or new judgments. No inference about omitted
attempts, other works or general literary quality.
