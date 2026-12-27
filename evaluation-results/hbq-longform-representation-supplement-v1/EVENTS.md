# Can separate event searches recover both passages?

After [one query lost every connection](README.md#can-600-words-capture-a-distant-connection),
test whether a single ranking crowds out one event. Use the same
two exposed novellas, six questions, 26 proposed clues, five
separated links and two 150-word grids. Freeze before computing the
new comparisons. This is development on known cases.

## Inputs and controls

Keep four blocks per case. Use [the original rarity weights](retrieval.py),
word boundaries, tie order and complete-span test. Compare three inputs.
Within each, compare pooling every query term once against reserving one
block per part. Neither ranking sees anchor IDs, quotes, coordinates,
map links, prior responses or scores.

1. Question only. Split the ordered sequence of eligible terms just
   before the middle term for odd lengths and in half for even lengths.
   Keep duplicates until after splitting. This mechanical control need
   not follow event boundaries. Pooling must reproduce the old baseline.
2. Event notes. Each **assertion** from the preexisting minimal map is
   a separate query. Do not add the question. The notes were prepared
   with source access and can reveal the answer. This measures finding
   supporting text given a proposed account, not generating that account.
3. Masked notes. Within each assertion remove every word occurrence
   in any consecutive three-word sequence also found anywhere in that
   book, before filtering short words. Compare case-folded alphabetic
   sequences ignoring punctuation. Keep empty parts. This cannot remove
   all indirect clues or make the notes independent.

In part order take each part's highest-ranked unused block with positive
score. Skip parts with no remaining match. Fill remaining places from
the pooled ranking. Also reverse the order of parts to measure priority
effects. Include a wrong-query control: average the coverage using each
other case's inputs from the same book. No retuning after seeing results.

## Outcomes

Count complete clues out of 26, cases with all clues out of six and
links with a clue on each side out of five. Report the difference in
link coverage versus pooling, with one case omitted at a time. Report
how many words the mask removes. Do not select a grid or ordering per
case. No population inference, quality score, human validation or
repeat grading. The uniform and position controls remain as previously
reported.

Consider separate event searches for wider testing only if they recover
at least three links on the primary grid, beat pooled notes by at least
one and beat wrong-case notes. Require a positive gain over pooling
with reversed order, with masked notes and on the shifted grid separately.
Do not promote or infer that retrieved passages suffice for judgment.
An improvement from adding notes alone does not count as a gain from
separate searches.
