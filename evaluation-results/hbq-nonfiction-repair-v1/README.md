# Can a repair count when the passage still fails?

**Yes.** Both the fraction of faithful lines and the direct rating
rewarded all eight partial repairs on both readings. Whole-passage
verdicts correctly stayed NO: the other error remained. The line check
located every transposition but did not beat direct on partial repairs,
so it **does not advance** under the [frozen rule](PROTOCOL.md).

For example, the theatre log gives both the cast and the curtain times.
Correcting who played the queen while leaving Friday and Saturday
swapped changed the line fraction from 1/3 to 2/3. Both readings still
failed the passage and identified the schedule as wrong. Correcting the
schedule too raised the fraction to 3/3 and passed the passage.

| Score | Partial repairs higher twice / 8 | Final repairs higher twice / 8 | Changed on repeat | Floor / ceiling per pass |
|---|---:|---:|---:|---:|
| Registry question, whole | 0 | 8 | 0/16 | 12 / 4 |
| All lines must pass | 0 | 8 | 0/16 | 12 / 4 |
| Fraction passing | 8 | 8 | 0/16 | 0 / 4 |
| Changed line alone | 8 | 8 | 0/48 individual lines | 16 / 32 individual lines |
| Direct, 1–7 | 8 | 8 | 2/16 | 0 / 4 |

The remaining partial comparisons tied twice. No reversals, losses,
single ties, abstentions or missing comparisons. Pass credit with half
for ties was .5 for the two whole decisions on partial repairs and
1 elsewhere. The stable gain rate difference between fraction and
direct was zero under every single-record omission for both repair types.
Mean absolute direct drift was .125 points; all other drift was zero.
All 16 variants per pass were assessed by each method. Derived line
scores share answers. The unchanged lines kept their verdicts in all
32 comparisons per repair type. No change in word count or unordered
vocabulary could distinguish any versions.

All three methods classified every family correctly on whole fidelity,
with only a 7 counted as fully faithful for direct. The registry's
single pointer located the error on all eight single-error texts twice.
That pointer cannot list both errors. The line check found the full
set in every version of all four families twice. This small synthetic
exercise tests transpositions, not the literary merit of a revision,
coverage of real archives or human preference.

The [design](design.py) was fixed at 7831594. Local replay verified
96 distinct first-attempt Sol/high sessions on 48 prompts. A separate
reconstruction checked sources, responses, localization and all ten
sets of rank transitions. Run `python -B analyze.py results.json` here
to reproduce the [aggregate](aggregate.json) from [scores](results.json).
Sessions remain private. The [earlier nonfiction comparison](../hbq-script-nonfiction-v1/README.md)
had different sources and tasks; this is not a rescore of those edits.
