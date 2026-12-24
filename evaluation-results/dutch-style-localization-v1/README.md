# Where does the writing stand out?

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
behavioural rating survey; Fig. 2 for coding). DH is development; keep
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
