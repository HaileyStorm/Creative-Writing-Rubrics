# Locating images noted by literary critics

**The five-word window failed the screen.** Its author-weighted credit
was .555, below single-word sensory strength (.588) and word length
(.565). The gap versus single words was −.032 [−.126, .048]; versus
center proximity it was +.045 [−.094, .181]. No reserve scores were
computed. These results concern locating an image, not its effectiveness.

| Signal | Marked higher / tied / lower | Credit [95% range] | Top hit | Poetry credit | Poetry top hit |
|---|---:|---:|---:|---:|---:|
| Five-word window | 1776 / 1 / 1958 | .555 [.453, .663] | .525 | .514 | .536 |
| Three-word window | 1943 / 4 / 1788 | .606 [.514, .698] | .500 | .574 | .357 |
| Single word | 1883 / 50 / 1802 | .588 [.522, .659] | .400 | .582 | .429 |
| Visual only | 1987 / 55 / 1693 | .597 [.543, .656] | .725 | .598 | .821 |
| Word length | 1728 / 558 / 1449 | .565 [.502, .632] | .400 | .551 | .429 |
| Center proximity | 2125 / 104 / 1506 | .511 [.372, .652] | .475 | .431 | .393 |
| Later position | 2026 / 0 / 1709 | .507 [.342, .676] | .325 | .520 | .393 |
| Constant | 0 / 3735 / 0 | .500 [.500, .500] | .371 | .500 | .361 |

Counts pool token pairs; credits weight authors equally. The five-word
window actually lost more pairs than it won in the pooled count.
Ranking the highest visual word was a stronger **secondary** lead:
top hit .725 [.525, .900] versus .371 for choosing a random matched
word. In poetry it reached .821 [.607, 1.000]. The highest-scoring word
can fall in the image without identifying the rest of the phrase.
This is not a replacement screen or a reason to open the reserve.

Of 698 tokens, 584 matched the norms (185/225 marked). One poem had no
match for any of its three marked words. The comparison covers 21/22
contexts by 20 authors, including 15/16 poem contexts by 14 authors.
Changing from three to five words reversed 936/3,735 pairs. Both
windows favored the marked word on 1,391 and the other word on 1,404;
three tied once and one twice. Across 573 eligible tokens mean absolute
drift was .385 sensory units (maximum 2.035). No repeated grading.

The [aggregate](result.json) includes all paired ranges. A separate
decimal recount verified window credit, pooled directions, reversals and
visual top hits. [Analysis](analyze.py) uses the frozen split below.

## Does a visual anchor find the rest of the image?

**It finds a useful starting word, but gives little evidence about
boundaries.** A five-word quote around the highest visual score
recovered .380 of marked words on average. Its F1 exceeded a random
anchor by .194 [.073, .321], but the difference from a five-word
sensory average was uncertain: +.113 [−.057, .286].

| Anchor | Anchor hit | Quote precision | Other four precision | Recall | F1 | Poetry F1 |
|---|---:|---:|---:|---:|---:|---:|
| Highest visual rating | .700 | .620 | .600 | .380 | .450 | .508 |
| Highest perceptual strength | .400 | .380 | .375 | .229 | .269 | .312 |
| Highest five-word sensory average | .525 | .490 | .481 | .283 | .337 | .361 |
| Longest word | .400 | .405 | .406 | .242 | .283 | .279 |
| Closest to center | .475 | .390 | .369 | .198 | .245 | .220 |
| Random matched word | .369 | .386 | .391 | .212 | .256 | .263 |
| Random given visual hit or miss | .700 | .638 | .623 | .385 | .456 | .523 |

The last row uses the reference marks for diagnosis only. For each
visual peak, replace it uniformly with another draw from all matched
positions of the same status (inside or outside, including itself).
Visual minus this control on the **other four** words was −.023
[−.106, .048], and −.044 [−.149, .050] in poetry. Contiguous marks
can explain the surrounding overlap once the anchor lands inside.
This does not establish that the selected quote is sufficient evidence.

This follow-up uses all 22 development contexts (20 authors), including
16 poems (14 authors). A quote can contain unmatched words, so the
previously excluded poem with no matched marked words now counts.
Center five tokens on each highest-scoring matched word; shift inward
at the edges. Average over tied maxima (two visual ties), then contexts
within author, then authors. Score against the union of marked tokens;
F1 is twice overlap divided by five plus the marked count, computed
before averaging. Ranges use 4,000 paired author resamples, seed 39707.
No repeat judgments, reserve scoring or whole-poem validation.

Run `python -B quotes.py VILD.html lancaster-39707.csv` for the
[aggregate](quotes.json). A separate decimal calculation reproduced
all five visual and random-control means on both panels.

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
