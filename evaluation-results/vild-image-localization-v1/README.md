# Locating images noted by literary critics

## Frozen development design

The [Verbal Images in Literature Database](https://ideas-block.com/projects/verbal-images/)
(VILD) records images selected from criticism. Use the English image and
its supplied English context, including translated material. A marked
word belongs to a noted passage. An unmarked word need not be nonimagistic.
The task is to locate that passage, not grade vividness, effectiveness or
a whole poem. No claim that the recorded boundaries were marked by the
original critic, that critics agree, or that the collection is representative.

[Preparation](design.py) pins the normalized public table rather than
the changing HTML wrapper. Of 94 rows, 29 lack a single bracket pair
and five disagree with the standalone image after tokenization. Merge
the 60 remaining rows into 46 contexts by author, title, genre and
token sequence, taking the union of marked positions. Drop one fully
marked context. Force authors seen in the initial examples into
development, then split remaining authors by alternating hash order.
The [manifest](manifest.json) binds 22 development and 23 reserve
contexts. Bracket structure and matches were processed for both; the
reserve is held out from scoring, not certified unseen. Context clipping,
position and overlapping phrases may make localization artificially easy.

**Hypothesis:** nearby sensory words can help locate the entire image
rather than just a prominent noun. At each word, average the
[Lancaster](https://doi.org/10.3758/s13428-019-01316-z)
Minkowski3.perceptual strengths of matched words up to two positions
either side, including the word. Use the [same norms](https://osf.io/48wsc/)
and letter/apostrophe rule as the [whole-poem test](../hbq-poetry-perceptual-strength-20261223/PROTOCOL.md).
No stemming or threshold fitting. Compare single-word strength,
single-word visual mean, letter count, proximity to the center, later
position and a constant. No marks, comments or title as scoring features.

Primary: within each excerpt compare every matched marked word with
every matched unmarked word, half credit for ties. Require at least one
of each; use identical positions for every predictor. Average first
within excerpt, then within author, then equally over authors. Report
coverage, pooled counts, top-position hit credit split across tied maxima,
and 4,000 paired author percentile resamples (seed 39707). Repeat
the calculation separately for poetry. Also compare one versus two
neighbors per side: stable orders, reversals, ties and score drift.
These are deterministic context changes, not repeated judgments.

Consider the reserve only if the two-neighbor rule beats both single-word
strength and center proximity by at least .05 with both lower paired
percentiles above zero, exceeds length, and retains positive gaps over
both primary controls on poetry. Require at least 15 eligible authors
overall and ten for poetry. No automatic unblinding. Do not use these
signals to change scoring defaults or equate a lexical match with a
literary judgment.

Run `python -B design.py VILD.html` and then `python -B analyze.py
VILD.html lancaster-39707.csv` on the pinned inputs. No excerpts,
comments, or individual annotations are redistributed.
