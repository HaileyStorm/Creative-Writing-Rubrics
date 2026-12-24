# Should a writer act on this suggestion?

**Do not use either review as an automatic veto.** Direct advice and
advice weighing what an edit might lose agreed on the same six proposals
to pursue across both readings. All six had consistent local gains. But both
methods screened out 11 more gains, along with all four consistent harms.
They retained just 6/17 useful changes on this definition. The
[frozen development screen](PROTOCOL.md) failed.

| Proposals | Kept / proposed | Kept gains | Missed gains | Harms excluded | Review net | Take all net |
|---|---:|---:|---:|---:|---:|---:|
| Stories | 4/16 | 4 | 8 | 0 | .250 | .750 |
| Poems | 2/15 | 2 | 3 | 4 | .125 | .063 |
| CWR critic | 3/15 | 3 | 5 | 0 | .188 | .500 |
| Generic critic | 3/16 | 3 | 6 | 4 | .188 | .313 |
| All | 6/31 | 6 | 11 | 4 | .188 | .406 |

The form and critic splits overlap. Net is the mean across drafts of
(retained gains − retained harms) / proposals. Declining everything gives
zero. The tradeoff review minus taking all was −.219 [−.286, −.107
when omitting one draft], and zero versus direct under every omission.
An exploratory break-even calculation values one harm at 2.62 gains
before screening matches taking all, using the same draft weights. This
is a sensitivity calculation, not an estimate of a writer's preferences.

Direct advice repeated on 31/31 issues (six change, 25 keep). Tradeoff
advice repeated on 29/31 (six change, 23 keep); two keeps became changes,
both on the same story. Neither used unsure. These are fresh same-model
readings in fixed order. Two change votes were required. The 31 questions
share eight drafts and can address the same passage.

## Winning an edit comparison is not improving the draft

The [earlier blind comparison](../hbq-revision-triples-v1/README.md)
assessed each whole edit against its original four times. Of the six
drafts with a unanimous preference between edits, three preferred edits
did not consistently improve the draft (r13, r14, r16). On r03 both
edits consistently improved the draft even though preference switched.
Use [the revision comparison helper](../../docs/benchmarking.md#did-the-preferred-revision-improve-the-draft)
to distinguish those outcomes. In the [summary](summary.json)
ORIGINAL_A means CWR and ORIGINAL_B generic.

Four of six edits with a retained proposal consistently improved their
draft versus one of ten without. That is an association after the fact.
The new reviewers saw no edits, but the earlier [target judges](../hbq-revision-targets-v1/README.md)
saw each proposed issue. No edited draft was regenerated with a filtered
list. A gain or harm is the judgment on the corresponding edit in both
display orders, not proof the proposal caused it. All texts and judgments
are AI-generated development evidence; no human preference follows.

Run `python -B analyze.py results.json` here in the source tree.
Local receipt replay verified 32 distinct sessions. A separate recount
using the raw messages and critic records matched all 124 decisions,
group totals and omission ranges. [Projected choices](results.json)
exclude explanations and private execution records.
