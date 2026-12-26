# Can the listener hear it? Does the record support it?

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
The schedule and analysis code alone do not establish collection.
After receipt verification, `python -B analyze.py PROJECTION_JSON`
requires the exact ordered slots, prompt hashes and recorded scores.
It rejects an incomplete panel. No individual session data, live
provider access or human ratings are needed to run the analysis.
