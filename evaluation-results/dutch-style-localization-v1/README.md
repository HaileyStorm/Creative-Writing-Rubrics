# Where does the writing stand out?

**Longer words located more listener-endorsed writing than the other
text controls in this story.** Where listeners' style and emotion panels
preferred opposite spans, mean word length followed style on 204 of 287
pairs, tied nine and favored emotion on 74. Position worked the other
way: the later span followed style only 105 times. These are associations,
not advice to lengthen words or a demonstration that style causes emotion.

## First-person DH results

| Predictor | Right / tied / wrong | Panel credit [omit one clip] | Opposed panels | Individual credit |
|---|---:|---:|---:|---:|
| Mean word length | 502 / 31 / 285 | .633 [.622, .651] | .726 | .614 |
| Word rarity | 484 / 0 / 334 | .592 [.579, .610] | .645 | .585 |
| Later position | 480 / 0 / 338 | .587 [.553, .617] | .366 | .566 |
| Repeated initials | 184 / 408 / 226 | .474 [.459, .495] | .425 | .479 |
| Punctuation | 226 / 284 / 308 | .450 [.433, .466] | .401 | .475 |
| Constant | 0 / 818 / 0 | .500 [.500, .500] | .500 | .500 |
| Human emotion mean | 530 / 1 / 287 | .649 [.624, .675] | by definition opposite | .611 |
| Other style listeners | — | — | — | .785 |

All 124 spans covered. One of 819 within-clip pairs tied on panel style.
The 287 opposing pairs exclude both style and emotion ties. Individual
credit pools 12,886 strict listener-pairs; 8,146 tied and 1,081 were
missing. The remaining style listeners predicted 10,091 correctly,
tied 46 and missed 2,749. This is inter-reader agreement, not repeat
grading. No model has been scored here. A future text method should
face length on the full panel as well as the disagreement subset.

Style had 31,893 observed word ratings (24–27 listeners per clip;
nine missing listener-clips), emotion 32,666 (25–27; four missing).
Four style span means hit the floor, 33 were within 10% of the scale
range of it, and none approached ceiling. No emotion means were near
either endpoint. These are span means, not single binary judgments.

Run `python -B analyze.py STYLE.xlsx EMOTION.xlsx` for the
[aggregate and all omission ranges](development.json). The [analysis](analyze.py)
uses spreadsheet coordinates because skipped clips leave gaps. It rejects
partial listener coverage within a clip. Clip keys were serialized as
strings to match the frozen JSON; all commitments reproduce unchanged.

## Frozen development design

[Hartung et al. (2021)](https://doi.org/10.1038/s42003-021-02926-0)
report separate groups of 27 Dutch listeners. After each recording and
a comprehension check, one group marked the transcript for noteworthy
writing (1 ordinary, 2 noteworthy); the other rated felt emotional
intensity (1–7). Responses can cover whole phrases or sentences. The
question here is whether text features locate the passages that stood
out *within the same clip*. This is neither whole-story quality nor a
judgment that any particular image helped. Text controls lack the audio.

Use the original first-person recordings' transcript rows only. The
third-person sheets are not independent behavioral ratings (Methods,
behavioural rating survey; Fig. 1 for coding). DH is development; keep
DM ratings closed for a separate prediction freeze. The same people
rated both stories. This protects a story, not an independent panel.
Workbook structure, text, clip membership and column presence were
inspected before freezing, not numeric judgments. No prior-exposure
certification. No raw passages, ratings or participant IDs redistributed.

From [the project](https://osf.io/w2uad/), download the original
[style workbook](https://osf.io/download/ymd5z/) and
[emotion workbook](https://osf.io/download/zrpw7/). Run
`python -B prepare.py STYLE.xlsx EMOTION.xlsx` and compare to
[manifest.json](manifest.json). [Preparation](prepare.py) checks file
hashes and word/clip correspondence. Each clip of n tokens yields
k = floor(n/10 + 0.5) spans with cuts at floor(j × n/k). Keep every
word. DH has 124 spans in nine clips; DM has 110 in eight.

Compare higher style endorsement for later spans, longer words, higher
mean inverse story frequency, more punctuation-bearing words and more
adjacent repeated initials. Count case-folded letters for lexical features;
use the supplied transcript tokens. Include a constant. No fitting.
Use the other panel's mean emotional intensity as a human cross-construct
comparator only, never as a text prediction. Report the text controls
separately on strict pairs where the panels favor opposite spans.

Compute each listener's mean over the span, then the panel mean. Exclude
missing ratings, never score them as ordinary. Audit out-of-range values
and availability before interpreting. Report strict pair credit within
clip (correct plus half prediction ties), human ties and missingness.
Primary measure pools all eligible within-clip pairs. Give leave-one-clip-out
ranges and a leave-one-listener-out peer comparison against individual
listeners on their strict pairs. This is sensitivity on one story, not
population uncertainty. No repeated model grades or promotion decision.
