# Seven-word imagery transfer: development screen

Question: can separately scoring perceptual resolution and literary function
recover reader distinctions that a combined imagery criterion misses? This is
a transfer test on structurally constrained non-poetic texts, not independent
poetry confirmation. The same research group's reader study was used before.

## Inputs and schedule

Use all 27 seven-whitespace-word texts from the 68-text [inventory](README.md).
Select by length alone before any control imagery values. This is the largest
single length stratum, with 351 possible pairs. Do not substitute another text
for a failure. Leave the 23 six-word texts and other lengths closed. Do not
start if a past attempt conflicts or source use is unresolved.

Run `python -B design.py PATH_TO_RETAINED_225B_PAYLOAD_ROOT` for the plan
digest. Keep the raw source pin and present the same three lines with only
trailing whitespace stripped. No source type, identifiers or reference values
in prompts. For transfer, say text instead of poem throughout both earlier
criteria. Each full pass has three separate sessions per text: split,
combined graded and direct. Split puts resolution and function in one response;
these are not independent ratings. Repeat each byte-identical prompt in a
fresh session on pass two. Use current-account GPT-6.1 Sol high, tools off,
no additional sampler settings, serial in plan order. Preserve every attempt,
native receipt, catalog, model, prompt, schema and sample identity. No retries
or replacements. Stop on uncertain contact, malformed response or failed
binding. No outcome-driven early stop.

Require 162 verified distinct sessions, both passes complete and all assigned
scores available before projecting any ratings. Require integer responses
within schema, exact nonblank contiguous evidence for positive resolution or
combined level and null evidence at zero. Null level or vividness makes the
screen incomplete. Freeze and replay predictions first. Report missingness
and keep any failed attempt. Do not grade the other 41 controls in this screen.

## Outcome

Use only the verified 51-file source version and the strict full-text and
unique-block rules in the identity audit. Accept integer Imagery 1–7; omit
invalid or missing values without imputation. Require exactly one matched
row per reader and item. Use the sign of the sum of rating differences over
readers valid for both texts. Report no-overlap pairs and ties separately.
No other subjective fields. Require at least 40 valid readers per text and
300 strict pairs, else inconclusive.

On strict pairs, give one for the correct direction, half for ties and zero for
reversals. Primary predictor: resolution alone. Compare each pass with graded
level, direct vividness, constant word count and the pinned Lancaster mean.
Report function separately as a diagnostic only. Report persistent correct
and wrong orders, tie transitions, flips, exact score changes, absolute drift,
floor and ceiling. Net stable = (correct twice minus wrong twice) / strict
pairs. Fixed comparators are not repeat judgments. Report mapped MAE against
item means using endpoint-linear maps to [0,1] for the three judgment arms.
Also compare separate item means and within-block pairs as sensitivities.

Use 4,000 paired draws (NumPy default_rng seed 20261226, multinomial readers
then texts), same weights across methods and passes. Recompute shared-reader
differences; weight distinct pairs by the product of text multiplicities.
Report percentile 95% intervals and undefined draws. These are development
uncertainties, not independent pair trials.

Advance to a separate six-word evaluation only if resolution gains at least
.05 over graded on **both** passes, does not trail direct or Lancaster on
either, beats .5 twice, and improves net stable over graded without losing
to direct. No secondary rescue. Report whether gains arise on combined-level
ties and how often new distinctions reverse. A pass motivates further
testing only. No promotion, reader validation of function or change to CWR.
