# Selected short-story repeatability: pooled saved-state results

This descriptive analysis uses three selected short stories, 178 HBQ leaves
per story and three planned cycles. A later retained snapshot recorded 213 of
216 planned requests accepted across HBQ and a separate comparator arm; the
remaining three HBQ packets are held. The figures below concern HBQ leaves
only. This is a partial, selected development study, not a population sample.

Across the 1,554 observed within-story leaf/cycle pairs, 1,480 agree
(95.24%). Six of those agreements are `CANNOT_ASSESS` in both cycles; those
matches do not represent successful assessment. On the fully observed later
two cycles alone, 511 of 534 leaf pairs agree (95.69%). These latter pairs
are included in the first total, not additional observations.

The missing first-cycle packets leave 24 leaf states unknown and therefore
48 of the 1,602 planned pair comparisons unobserved. For each of those 24
leaves, the two saved later-cycle states agree. If a missing state is allowed
to take any of the four verdict states independently, it can match neither or
both later states. The resulting descriptive full-plan agreement bounds are
1,480–1,528 out of 1,602 (92.38%–95.38%). These are logical bounds under the
stated assignment space, not confidence intervals or probabilities. They do
not impute the missing states or establish that each assignment is a valid
literary judgment.

The comparisons share stories, leaves and cycle outputs; they are dependent.
Agreement is sensitive to the mix of verdict states and does not establish
correctness, human alignment, general reliability, model equivalence, or
superiority over the comparator. Saved receipt fields report the requested
model and settings, but backend model attestation and physical-contact
cardinality were not independently established. No held request was retried or
released for this analysis, and no human target was read for it.

## Do the focused depth scores repeat?

The [balanced depth score](../psychdepth-strategy-20261223/README.md#does-focusing-on-psychological-depth-help)
preserved the same strict order as full HBQ on all three story pairs in
both complete cycles. Yet its largest score change was 8.33 points versus
1.08 for full HBQ. The focused score gives a single changed answer more
influence. Of 36 focused leaf comparisons, only one characterization
verdict changed; the subtext and emotional-effect verdicts all repeated.

| Method | Strict order retained / 3 | Same direction as full HBQ per cycle / 3 | Unchanged scores / 3 | Mean / maximum absolute change | Floor / ceiling out of 6 |
|---|---:|---:|---:|---:|---:|
| Full HBQ | 3 | 3 | 0 | 0.96 / 1.08 | 0 / 0 |
| Balanced | 3 | 3 | 2 | 2.78 / 8.33 | 0 / 0 |
| [Pooled assessed answers](../psychdepth-strategy-20261223/README.md#can-one-changed-answer-erase-the-apparent-advantage) | 3 | 3 | 2 | 3.03 / 9.09 | 0 / 0 |
| Weakest area | 3 | 2 | 3 | 0 / 0 | 2 / 0 |
| TTCW14 adaptation | 3 | 3 | 2 | 2.38 / 7.14 | 0 / 0 |

Changes use percentage points of each score range. None of the methods
tied or reversed a pair across cycles. Weakest area repeatedly disagreed
with full HBQ on one pair and put the same story at zero twice. Counts
within the outer 10% equal exact endpoint counts. Method agreement is not
human agreement. With only three selected stories, these dependent ranks
cannot support a population interval or justify changing the score.

[Aggregate](facet-repeat.json) · [Reproducer](facet_repeat.py). Run
`python -B facet_repeat.py SNAPSHOT_DIRECTORY` with the retained score
reports and snapshot in their original private layout. The analysis
matches source paths and prompt/schema commitments across cycles 1 and 2,
checks the 138 HBQ response commitments against the six full scores and
uses the six accepted TTCW14 responses from those cycles. The focused
rules reuse HBQ judgments, not additional independent calls. Cycle 0
is excluded for every method. No held response is opened or imputed.

## Reproduction and scope

`aggregate.json` contains pooled counts and opaque source commitments only.
`reproduce.py --observed <private-file> --unstable <private-file> --bounds
<private-file>` regenerates it from three retained, digest-pinned **derived**
projections. It checks the cycle totals, transition totals, missing-cell
condition, and agreement bounds; it does not regenerate those projections
from original records. The private projections, underlying source texts,
individual responses, case/leaf identifiers, and held records are not
published here. A source-level audit of those records and their local hashes
is retained separately; the public aggregate alone cannot independently prove
native admission, provider identity, or the source-to-projection derivation.
