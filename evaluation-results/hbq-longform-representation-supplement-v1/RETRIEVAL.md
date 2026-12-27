# Can a question recover both ends of a link in 600 words?

The [citation audit](README.md#did-full-text-citations-reach-both-ends-of-the-dependency)
found that a full-text answer can cite only one side of a proposed
narrative connection. Test a possible first step for evidence review:
select passages locally before asking for a judgment. This is a
retrospective development exercise. The two books, six case questions
and proposed source anchors are already known. Freeze this comparison
before computing retrieval results. No human judgments or new model calls.

## Selection without the map

Use only the full narrative and the existing case question as input to
each selector. No answer text, prior verdicts, anchor words, case IDs,
section boundaries or map coordinates in the ranking. The question
itself was written with knowledge of the work. This is not automatic
discovery of questions or an independent benchmark.

Split each narrative into consecutive 150-word blocks by whitespace.
Drop a short final block from the candidate pool, retaining any missed
anchors in the denominator. Select four distinct blocks, exactly 600
words. Preserve offsets in the unnormalized narrative. Do not concatenate
adjacent blocks for the hit test. Compare:

- **Lead:** the first four blocks.
- **Spread:** blocks at the midpoints of four equal portions of the
  candidate list, rounding zero-based indices down.
- **Lexical:** rank blocks by the sum over distinct shared terms of
  `log((1+B)/(1+df))`, with B the number of blocks and df the number
  containing that term. Break ties by earlier block.
- **Diversified:** greedily recompute that score, dividing each term's
  weight by one plus the number of previously selected blocks containing
  it. This may find a second clue or suppress a recurring name needed
  at both ends. Same tie rule.
- **Uniform:** exact expected coverage for a draw of four distinct
  blocks without replacement. This is a calculation, not repeat grading.

Use case-folded alphabetic sequences of length at least three, retaining
common words. Terms absent from the book cannot contribute. No stemming,
synonym expansion or title-specific rules. For both lexical selectors
also substitute each of the two other questions about the same book.
Score their selections against the original case, averaging the two
controls per case. This checks whether a hit depends on the right query.

## Decision

A clue is recovered only if its complete original character span fits
in one selected block. For the five cases with two separated regions,
require at least one recovered clue in each region. Merge touching
source windows as in the citation audit. Also report all 26 individual
clues, and all-clues recovery on six cases including the one continuous
exchange. Count clues that straddle a block boundary or fall in the
dropped tail. Show which failures are unavoidable for this block grid.
For a boundary check only, shift the grid by 75 words, dropping the
partial blocks at both ends. Never choose the better grid per case.

Advance diversification for further review only if it reaches both
regions on at least three of five cases, exceeds lexical by at least one
case, beats the wrong-question control and recovers at least as many
individual clues as lexical. On the shifted grid require no fewer
two-region successes than lexical. Report differences omitting one
separated case at a time. Cases share two books; no population interval,
literary score, automatic admission or deployment follows. The two
regions identify source locations, not necessarily independent evidence.
Even a complete hit cannot certify knowledge, causality or interpretation.
This comparison does not authorize replacing raw text with excerpts.
