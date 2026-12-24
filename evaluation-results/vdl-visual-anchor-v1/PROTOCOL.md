# Visual anchors: prospective source-transfer test

Question: within a sentence containing both visually descriptive and
other language, does the word with the highest Lancaster Visual.mean
locate a human-marked visual segment? This freezes a **secondary** finding
from [VILD development](../vild-image-localization-v1/README.md) on a
different source and construct. This is localization, not vividness,
literary quality, or a change to CWR scoring.

Use [VDL R20190521](https://vdlang.github.io/) and the same
[Lancaster norms](https://osf.io/48wsc/). Cite
[Gaizauskas, Wang & Ramisa (2015)](https://aclanthology.org/W15-2805/)
and [Alrashid, Wang & Gaizauskas (2019)](https://www.josiahwang.com/publications/isa19.pdf).
Use the two annotators covering all eight annotated Oz chapters
(1, 3, 5, 7, 9, 11, 13, 15). Exclude all other annotators, chapter
files, sentence-level labels and Brown samples. No author/title overlap
found with VILD. This is one book, not eight independent works.

Before opening segment files, pin every sentence's token offsets and
maximizers with [freeze.py](freeze.py) and [manifest.json](manifest.json).
The archive, its README, corpus structure, original papers and published
guidelines are available; the item labels have not been used to choose
predictions. No assertion of universal prior non-exposure. Check all
brat text-bound records against the original offsets. Use the union of
marked intervals, excluding gaps between discontinuous pieces. Count a
word only if fully inside; report boundary crossings. Never repair spans
to improve performance. Exclude any sentence with no matched marked
or no matched unmarked token for the annotator being evaluated.
Report fully marked, unmarked and lost coverage separately.

Use the same exact-match positions for every method. A tied maximum
splits one unit of credit equally among all winners. Constant thus gives
uniform selection over matched words. Compare Visual.mean against
constant, single-word perceptual strength, center proximity and word
length. Report later position and both sensory windows as secondary.
Average within chapter and annotator, then equally over chapters and
annotators. Give paired 95% percentile ranges from 10,000 shared chapter
resamples (seed 20190521), leave-one-chapter-out ranges, and per-annotator
results. Report word-level inter-annotator overlap and agreement, not
as repeat grading. All predictors are deterministic; no model dispatch.

Require at least 100 eligible sentences per annotator and coverage of
all chapters. For a positive transfer result require +.05 or better
and lower paired percentile above zero versus **each** primary control,
with positive differences for each annotator. Otherwise no advance.
No rescue via other views or opening the VILD reserve. Report negative
results. Keep source texts, markings and individual predictions local.
