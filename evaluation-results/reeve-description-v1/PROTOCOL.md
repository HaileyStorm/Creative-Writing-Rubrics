# Finding descriptive passages beyond Oz

Use Jonathan Reeve's [description-detection data](https://github.com/JonathanReeve/description-detection/tree/9d037dc21753e26f780c3d56d5a880340963451a)
linked from [chapter 3](https://dissertation.jonreeve.com/03-images/ch-3-v01.html).
The chapter describes hand-labeled literary passages, including selected
unambiguous examples. The JSON lines have only text, label and answer;
there is no proof of individual annotation provenance, rater count, book
membership or independence. This is a new file for this test. Structure,
label vocabulary, text uniqueness, lengths and a published example were
available before analysis. No use of held VILD or VDL annotations.

Transfer the [Oz search](../vdl-visual-anchor-v1/search.py) scores without
fitting. Primary: sum the top three Lancaster visual means across distinct
matched words (all if fewer). Compare peak visual using the application
lookup, top three general perceptual strengths, token count and constant.
One original line per record regardless of internal sentence breaks.
Group by case-folded whitespace-normalized text, retain the first record
for prediction and exclude any group with conflicting accepted labels.
No match means abstain for all methods. [Freeze](freeze.py) with
`python -B freeze.py data.json LANCASTER_CSV` and check [the digest](manifest.json)
before joining labels. The raw files and per-passage scores stay private.

Primary: use only accepted desc versus accepted notdesc. Within each
exact token length, compare all differently labeled pairs, pooling pairs
with half credit for ties. Also report unrestricted comparisons and
a sensitivity treating rejection as acceptance of the other class,
dropping conflicting groups. Report support, missingness, score ties,
endpoints and top-decile precision with proportional cutoff ties (round
budget up). For paired descriptive ranges, divide raw file positions
into 20 contiguous near-equal blocks by floor(20 * index / 1066).
Resample blocks 4,000 times with replacement (seed 20190521), multiplying
pair endpoint multiplicities; also omit one block at a time. These blocks
are not claimed to be authors, books or independent readers.

Require both accepted classes with at least 50 supported passages each,
at least 100 length-matched pairs, .65 primary credit and a lead of .03
with a positive lower paired percentile over both peak and sensory scores,
plus a positive gap over length unrestricted, before considering a search
aid. If either accepted class is missing, report the failure; never promote
from the rejection sensitivity. No new labels, grader calls, independent
repeat judgments, literary quality or scoring claims.
