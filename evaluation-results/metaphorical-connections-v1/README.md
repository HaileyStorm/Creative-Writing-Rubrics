# Can a poem convey a metaphor without naming its parts?

**The recovery test failed.** On six metaphor prompts, counting how
many of the two prompt nouns appeared earned .690 ordering credit.
Trying to recover both nouns from the rest of the poem earned .545.
Leaving the nouns visible raised that to .673. The model may rely on
literal cues, and hiding the nouns can also damage a meaningful line.
These results do not justify rewarding repetition or penalizing implicit
metaphors.

[Gero and Chilton](https://aclanthology.org/W18-0901.pdf) asked whether
poems communicated a given metaphor. Their [repository](https://github.com/kgero/metaphorical-connections/tree/dd1a81d5d630e1c796cdb704cfc075880c98706f)
contains 186 poems and category flags from two evaluators. We
[committed predictions](https://github.com/HaileyStorm/Creative-Writing-Rubrics/commit/e0afc66)
for 109 before analyzing those flags. Four other prompts (77 poems)
remain outside outcome analysis and scoring. The paper gives aggregate
outcomes and examples, so this is development evidence.

| Predictor | Right / tied / wrong | Equal-prompt credit [95% range] |
|---|---:|---:|
| Weaker gain, nouns hidden | 145 / 0 / 159 | .545 [.340, .709] |
| Theme gain | 132 / 0 / 172 | .416 [.220, .606] |
| Image gain | 154 / 0 / 150 | .564 [.394, .763] |
| Average gain | 132 / 0 / 172 | .462 [.314, .573] |
| Stronger gain | 141 / 0 / 163 | .435 [.336, .542] |
| Weaker gain, nouns visible | 192 / 0 / 112 | .673 [.501, .839] |
| Distinct prompt nouns | 162 / 84 / 58 | .690 [.581, .811] |
| Total mentions | 163 / 72 / 69 | .680 [.587, .797] |
| Word count | 169 / 8 / 127 | .528 [.323, .695] |
| Constant | 0 / 304 / 0 | .500 [.500, .500] |

Gain is the change in masked-word log probability when the poem precedes
a fixed probe. The primary score takes the smaller gain across the two
nouns. Counts pool 304 different-outcome pairs; credit averages within
each prompt first, then over prompts. This explains why the primary
method lost more pairs than it won despite exceeding .500. Omitting
one prompt at a time gave .499–.634. The paired gap was −.127
[−.212, −.031] against leaving nouns visible, −.144 [−.345, .043]
against distinct nouns and +.017 [−.218, .320] against length.
With just six prompts, the 10,000 paired prompt resamples are descriptive.

All 109 poems had predictions. Only the metaphorical flag was set for
26, only failure categories for 79. Three had both, and one had no flag
at all (missing, not failure). The primary comparison excludes those
four and 582 tied pairs. Treating the three divided judgments as a
middle category yielded 350 strict and 583 tied pairs, credit .554
versus .675 visible and .683 for distinct nouns. Individual evaluator
votes cannot be reconstructed.

Fifty poems named neither noun, 28 named one and 31 named both. These
are the floor, middle and ceiling of the 0–2 distinct count; the log
gains have no fixed scale endpoints. Hiding nouns reversed 71/304
orders and preserved 233, with no ties. This is input sensitivity,
not repeated grading. No direct judge or CWR verdict was collected.
The assigned connection is not a measure of overall poetic quality.

## Does one side of a metaphor help recover the other?

**The [cue test](RELATION.md) failed, particularly on implicit images.**
We gave the model the assigned image noun when recovering the theme,
then reversed the roles. The interaction score averages how much the
poem improves the usefulness of these clues relative to no poem.
The primary comparison requires the two poems to use each assigned
noun equally often. That leaves 57 of 304 strict pairs, from 59 poems
across all six prompts. Another 193 matched pairs tied on the reference.

| Matched on both counts | Right / tied / wrong | Equal-prompt credit [95% range] |
|---|---:|---:|
| Interaction | 28 / 0 / 29 | .468 [.353, .583] |
| Mean gain with clues | 27 / 0 / 30 | .486 [.373, .605] |
| Original visible minimum | 34 / 0 / 23 | .666 [.451, .863] |
| Original hidden minimum | 28 / 0 / 29 | .528 [.333, .701] |
| Word count | 31 / 1 / 25 | .515 [.276, .756] |
| Distinct nouns or constant | 0 / 57 / 0 | .500 [.500, .500] |

The paired gap to visible recovery was −.198 [−.465, .098]. The two
directions of the clue disagreed on 24/57 pairs, agreed on 33 and
never tied. These are different inputs, not independent readings.
All 109 development poems had both predictions. Log probability
differences have no fixed endpoints. The original missing and divided
labels remain excluded.

| Subset | Prompts | Poems in strict pairs | Interaction right / strict | Credit | Visible | Length |
|---|---:|---:|---:|---:|---:|---:|
| Neither noun appears | 5 | 35 | 13/38 | .308 | .579 | .646 |
| At least one appears, counts matched | 5 | 24 | 15/19 | .806 | .739 | .400 |
| Same nouns present, counts may differ | 6 | 74 | 43/78 | .543 | .700 | .502 |
| All | 6 | 105 | 170/304 | .510 | .673 | .528 |

The first two rows partition the primary set. On the 19 pairs with a
named cue the lead over visible recovery was only .067 [−.233, .333].
An exploratory check restricted to four prompts with both types of
comparison found higher interaction credit for named cues in all four.
The mean gap was .622. Omitting one poem gave .593–.685 for the 45/51
omissions preserving all four prompts; the other six lost a comparison.
Different poems occupy the two groups. These results do not show that
adding a noun improves a poem or that the model understands the link.

Run `python -B relation.py CSV MODEL_DIRECTORY NEW_PRIVATE_CUES_JSON`,
then `python -B mentions.py CSV PRIVATE_PREDICTIONS_JSON PRIVATE_CUES_JSON`.
The [analysis](mentions.py) pins both files. A separate ordered-pair
recount verified interaction credits and direction reversals in all five
sets. [All paired ranges](mentions.json). No reserved prompt was used.

## Reproduction

Follow the [protocol](PROTOCOL.md), then run
`python -B analyze.py CSV PRIVATE_PREDICTIONS_JSON`.
The [local predictor](predict.py) used the quantized multilingual
BERT model from [Xenova](https://huggingface.co/Xenova/bert-base-multilingual-cased/tree/17016e764a76e30ed904bc251df4510f27b7f23f)
with ONNX Runtime 1.27.0 CPU, two threads, tokenizers 0.23.1 and NumPy
2.4.2. Other runtimes can change the prediction digest. A separate
ordered-pair recount verified all 20 point estimates and counts.
[Analysis](analyze.py) · [Full paired results](result.json)
