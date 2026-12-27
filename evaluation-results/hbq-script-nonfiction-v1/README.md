# Can the listener hear it? Does the record support it?

**Do not advance the extra audit instruction in either form.** On
scripts it had no room to improve on the original questions. On
nonfiction it repeated every target answer exactly, but rejected 12
of 16 texts, including both versions of three intended preservations.
This exposes a problem with the fixtures as well as the limits of
repeatability.

| Form and method | Losses detected twice / 4 | Alternatives preserved twice / 4 | Total / 8 | Target floor → repeat | Ceiling → repeat | Changed scores / 16 |
|---|---:|---:|---:|---:|---:|---:|
| Script registry | 4 | 4 | 8 | 4 → 4 | 12 → 12 | 0 |
| Script audit | 4 | 4 | 8 | 4 → 4 | 12 → 12 | 0 |
| Script direct | 4 | 4 | 8 | 2 → 1 | 11 → 11 | 1 |
| Nonfiction registry | 3 | 1 | 4 | 9 → 10 | 7 → 6 | 1 |
| Nonfiction audit | 2 | 1 | 3 | 12 → 12 | 4 → 4 | 0 |
| Nonfiction direct | 2 | 2 | 4 | 1 → 1 | 7 → 7 | 6 |

All 16 target scores per method and form were numeric on each pass.
Binary NO and YES are the two endpoints. Direct uses 1 and 7. Dropping
one pair at a time left both script success gaps at zero. On nonfiction
the audit minus registry gap ranged from −.143 to zero, and audit minus
direct from −.286 to zero. These are sensitivity ranges, not confidence
intervals. The audit gained no families over the registry in either form.

## When a stable rejection is reasonable

In the ticket example the supplied record gives Ivo's reason for keeping
the tickets. The unchanged narrator also says the interviewer moved on
to seat prices. The record does not say that. Both packets rejected
the base twice and cited the unchanged sentence. Similarly, the orchard
counts do not establish that the survey took up two ruled lines. The
audit cited that opening and rejected both versions twice. In the harbor
example the audit rejected the base twice, citing the line that calls the
harbor source a clerk. The registry accepted it twice.

A locator cannot tell us the judge's reasoning. These are plausible
competing explanations, not corrected labels. Keep all misses. A future
test should supply records that cover every factual assertion in the
frame and distinguish a local edit judgment from whole-text fidelity.
Direct ranked the base higher on all four nonfiction losses twice, yet
only two met the pass/fail rule: the workshop edit and the ticket base
each received a 4 on the first pass.

## What a broader score hides

| Form and packet | Losses with base higher twice: target / equal / weighted | Preservations tied twice: target / equal / weighted |
|---|---:|---:|
| Script registry | 4 / 3 / 4 | 4 / 2 / 2 |
| Script audit | 4 / 3 / 3 | 4 / 2 / 2 |
| Nonfiction registry | 3 / 4 / 4 | 3 / 2 / 2 |
| Nonfiction audit | 2 / 3 / 3 | 4 / 2 / 2 |

Each cell compares four pairs. On the station clock, both audit target
answers stayed YES, yet the weighted fraction favored the audible
three-strike edit on pass one and the spoken time on repeat. Conversely,
the nonfiction registry fractions distinguished all four losses even
though the target rejected both ticket versions. A persistent tie can
mean two failures. No script question was unassessed. Of 384 nonfiction
answers per packet, 33 registry and 35 audit answers were inapplicable;
one more audit answer could not be assessed.

## Which checks changed twice?

The orchard edit substituted a total and a ratio for two counts.
Both audit readings changed **source transparency** from NO to YES
while **factual fidelity** stayed NO. The registry readings disagreed
on whether fidelity changed at all. In the station-clock edit, both
packets passed audio legibility throughout and changed the silence
criterion from NO to YES twice. Both gave inconsistent answers about
voice distinction. A repeated change in one question cannot establish
that the passage improved overall.

| Target verdict, base → edit | YES → NO | NO → NO | YES → YES | Disputed |
|---|---:|---:|---:|---:|
| Scripts, registry | 4 | 0 | 4 | 0 |
| Scripts, audit | 4 | 0 | 4 | 0 |
| Nonfiction, registry | 3 | 3 | 1 | 1 |
| Nonfiction, audit | 2 | 5 | 1 | 0 |

No target changed from NO to YES twice or lacked a binary judgment.
Run [revision.py](revision.py) from this source checkout to regenerate
the [breakdown by intent and question](revision.json). This retrospective
analysis applies the [revision helper](../../docs/benchmarking.md#which-checks-improved-twice-and-which-still-fail)
to existing readings. The direct scale has no 12-question bank.

## Evidence and other questions

On scripts, the audit cited the changed block twice on 16/16 texts,
versus 10 registry and 16 direct. On nonfiction those counts were
8, 10 and 9. A [position rule](LOCALIZATION.md) hit 16/16 nonfiction
texts. The audit repeated eight nonfiction citations outside the edit;
those can still point to a real problem in the surrounding prose.

Across the other 11 questions on 16 texts, two script answers changed
from NO in both registry readings to YES in both audits. Six nonfiction
answers switched the other way. [Disagreement across instructions](SPILLOVER.md)
exceeded average within-instruction disagreement by 0.57 percentage
points on scripts (omit one pair: 0–1.30) and 3.69 on nonfiction
(0.97–4.22). These are overlapping comparisons, not independent trials.

## Design

This [development screen](PROTOCOL.md) tests two ways a plausible piece
of writing can fail a specific brief. In a radio scene, a silent light
can tell the script reader that a message was saved while leaving the
listener guessing. In creative nonfiction, replacing a speaker's reason
with a more poignant one can make an effective passage misquote its
source. A useful check should also accept an audible implication or
an accurate paraphrase.

The [fixtures](cases.py) comprise 16 AI-authored pairs. Each form has
four intended losses and four intended preservations. All archive records
are invented for this exercise. The script judgments concern written
instructions for sound, not a performance. These are proposed contrasts,
not human quality judgments.

## How to read the comparison

- The **registry** packet asks 12 selected questions from the relevant
  bundle. The **audit** adds guidance to the first question only.
  **Direct** asks for one targeted 1–7 rating. Each version is judged
  separately, with two fresh readings per method.
- Success on a loss requires the base to pass and the edit to fail on
  both readings. Preservation requires all four passes. For direct
  judgments a 4 is unresolved for this decision, but remains an observed
  score when measuring numeric movement. Unassessed binary states do
  not count as NO.
- In the [analysis](analyze.py), the target, equally weighted fraction
  and question-weighted fraction are separate. The two fractions use
  only assessed answers; no assessed answers means no numeric score.
  They are not three independent gradings or full CWR scores.
- Compare changes on the other 11 questions between instructions with
  changes on repeat under the same instructions. A changed answer in a
  different session need not be caused by the extra guidance. A line
  locator in range does not establish that the evidence supports the answer.
  A [position-only check](LOCALIZATION.md) finds the edited passage in
  all 16 nonfiction texts without consulting any source facts.

The [frozen schedule](https://github.com/HaileyStorm/Creative-Writing-Rubrics/commit/db26061c37868484eb6f23a78c9abebc0cf8100b)
has SHA-256 `ae871a85403d6d9144a75a983a6a73ca2b6346c5af907277143e90a970b809b6`.
From the source checkout run `python -B design.py` in this directory.
All 192 first attempts completed in distinct recorded Sol/high sessions.
Local replay verified 96 prompts twice, followed by an independent
raw-response check and a separate recount of the primary decisions.
Run each of [analyze.py](analyze.py), [localization.py](localization.py)
and [spillover.py](spillover.py) with [results.json](results.json) as
its argument to reproduce the [primary report](aggregate.json),
[locator report](localization.json) and [other-answer report](spillover.json).
Native session records remain private. No human ratings were collected.
