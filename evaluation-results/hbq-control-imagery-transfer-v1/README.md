# Can a vivid image be inert? A transfer screen, not poetry confirmation

The [source study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12675506/)
includes non-poetic three-line controls adapted from generated texts.
The study deliberately minimized figurative language and emotional depth.
This offers a test of a potential mismatch in the [graded imagery scale](../hbq-graded-imagery-41-20261223/criterion.txt):
a clear sensory impression may receive only 2/4 if it does not carry
meaning. A reader can still picture it clearly. The controls use the same
study and participant pool. Neither their provenance nor their text form
supports independent literary confirmation.

## Input audit

Run `python -B inventory.py PATH_TO_RETAINED_225B_PAYLOAD_ROOT` with the
pinned local source preparation. No ratings or new grades enter this audit.
Of 70 controls, exclude C004 (source variant) and C001 (Table 1 example).
The latter has a different last word in the retained stimulus and the
published table, so normalized exact text matching alone would miss it.
Across all 210 source items there were no duplicate normalized texts.

The 68 remaining texts have 2,278 possible pairs. **709 have equal word
counts**, including 90 also in the same presentation block. Another 208
share only a block. There are 3, 25, 27, 11, 1 and 1 texts of lengths
5 through 10 respectively. Pairs reuse texts. Counts precede any reader
ties, missing ratings or model failures. Membership SHA-256 (sorted IDs,
LF separated, no trailing LF):
`3c9895b674542bc1f7bf51835b0d1f8db9260f51f0714bcf51523c1dd739a0fd`.

The old preparation has ten planned rows for 63 items and thirty for
five. These are not receipts. Prior grading and reader exposure must be
reconciled before use. No claim of unused material, no dispatch and no
permission to retry a previous request follow from this inventory.

## Prospective development question

Compare two separate judgments of **perceptual resolution** and **literary
function** with the existing combined scale and direct vividness. Resolution
asks how specifically a reader can locate or sense an event without adding
unstated details. Function asks what the writing loses if that detail is
removed. Keep both outputs visible, but use resolution alone to predict
reader imagery. Do not award resolution for thematic importance or require
metaphor. A successful split should distinguish equally short literal texts
that the combined scale ties, without merely trading ties for reversals.

Before any collection, freeze exact prompts, scoring, repeats and source
eligibility. Freeze verified predictions before projecting reader imagery.
Use within-control equal-word pairs as primary, all control pairs and
same-block equal-word pairs as sensitivities. Do not pool poems with
controls: a method identifying text type could appear accurate without
ranking either group well. Report matched first and repeat agreement,
persistent errors, ties, reversals, floor/ceiling, coverage, mapped error
and paired reader/text resampling. Word count earns half credit by
construction on strict equal-length pairs. A lookup replay is not a second
reading. A favorable result could motivate literary testing; it would not
validate the function judgment or change a default.
