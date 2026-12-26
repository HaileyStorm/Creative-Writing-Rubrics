# Does the poem support both sides of its metaphor?

[Gero and Chilton (2018)](https://aclanthology.org/W18-0901.pdf)
asked two evaluators whether a poem communicated its assigned metaphor.
Use their [186-row CSV](https://github.com/kgero/metaphorical-connections/tree/dd1a81d5d630e1c796cdb704cfc075880c98706f)
SHA-256 b8432296961761c01ed19147d05ac7500b2cf085291eccf66334a4292c8cd37e.
The paper reports success rates by prompt. Example prompts anger and
surrender go to development. Add the first four remaining prompts in
ascending SHA-256 order of the UTF-8 prompt. Keep four whole prompts
out of scoring and label analysis. All rows were parsed to check the
header, prompt sizes and uniqueness (186 distinct trimmed, case-folded
poems). Public examples and prior model exposure limit independence.
No poem text, individual labels or external grading.

**Candidate:** if the poem develops an image that connects the two
domains, its remaining language should help recover *both* prompt nouns.
Replace exact occurrences of either noun (case insensitive, whole word)
with an ellipsis to deny simple copying. Append the fixed probe
"The theme is [MASK]." or "The image is [MASK]." to the remaining text.
Use the same local quantized multilingual BERT and tokenizer as the
[two-word test](../two-word-aptness-v1/predict.py). Mask every subtoken
of the lower-case target simultaneously. Subtract mean log probability
on the probe alone from that with the poem. Rank by the weaker of the
two gains. This tests dual support, which need not imply an actual link.

Controls: either gain alone, arithmetic mean, stronger gain, number of
distinct prompt nouns present (0–2), total mentions, whitespace word
count and constant. Also run the same two probes without removing noun
mentions, to measure sensitivity to copying. Round gains to six decimals
before aggregation. Save all development predictions and commit their
digest before interpreting any CSV outcome. No model fitting or retries
selected by outcome.

Primary: rank poems within prompt against unanimous success (only
metaphorical marked) versus unanimous failure on success (metaphorical
absent, at least one other category marked). Exclude divided success
votes and report their number. Secondary: put divided votes between
success and failure. Omit tied references. Average correct plus half
ties per prompt, then equally across informative prompts. Show pooled
counts, omissions, endpoints where bounded, paired 95% percentile ranges
(10,000 prompt resamples, seed 186), leave-one-prompt-out sensitivity
and order changes with versus without removal. No independent repeat
grading; deterministic replay and input changes do not count.

Require all development predictions, at least five informative prompts,
.65 primary credit, a .03 lead over each control including unmasked
minimum, and a positive lower paired limit against word count and
distinct mentions to consider further testing. Never open reserves
automatically. No change to CWR scores; the target is a particular
metaphorical connection, not beauty, overall quality or vividness.

Prediction commitment before outcome analysis: 109 poems across six
prompts; 77 poems across four prompts held aside. Private prediction
JSON SHA-256 `7c0f539c9341a47b6a2bd50e81c2ab4086ab3e58f9e8097decd4b7a7b3d8a8c8`.
Run `python -B predict.py CSV MODEL_DIRECTORY NEW_PRIVATE_JSON` with
the [same local files](../two-word-aptness-v1/README.md).
