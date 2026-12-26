# Do vivid words also make an apt metaphor?

The [HAUSER development comparison](../hauser-simile-quality-v1/README.md)
found .650 within-source quality credit for the mean strength of newly
introduced words. Check that exploratory signal on the [already analyzed
development set](PROTOCOL.md), not the reserved 157 expressions. The
target here is how well a two-word metaphor captures a topic in context.
The sentences and expressions differ, and there is no literal rewrite.
This is a transfer screen, not independent confirmation.

Use the same pinned Lancaster file and six perceptual means as
[HAUSER](../hauser-simile-quality-v1/sensory.py). Require both words
(127 of 143 before checking surrounding text). Average their vectors.
Primary predictor: mean of its six entries. Secondary: does the phrase
add a specific sensory feature not supplied by its surroundings? Take
the largest positive difference between the phrase and background on
any one sense, zero if none. Background is the mean over distinct matched
words outside the expression, excluding repeats of either constituent.
Use the existing visual-anchor tokenizer and no lemmatization. Omit
cases with no background for every method. Also report the strongest
phrase modality alone, visual alone, background mean, earlier masked
sentence prediction and lift, whitespace sentence length, constant and
human familiarity and concreteness. The latter two are not deployable.

Primary outcome APTc; secondary CON as a construct check (omit CON as
a predictor here), and APTc minus APTi for context dependence. Use the
original paired component bootstrap and report within-component APTc
as well. Compare each sensory hypothesis to all controls and each other.
Keep .600 and .030 leads over sentence prediction, lift and length,
with a positive lower paired limit versus sentence prediction, as
minimum conditions to consider further development. Neither predictor
can trigger release or reserve access. No repeat grades, model calls
or estimates of individual-reader change.
