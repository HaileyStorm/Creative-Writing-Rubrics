# Can the image explain the ending without answering the question?

**Yes, but the split prompt did not pass the [screen](PROTOCOL.md).**
It kept eight of eight single-link contexts above their disconnected
controls on both readings, versus seven for the feature prompt. Yet
both methods classified all four contexts correctly twice for only
three of four images. They missed on different images. Omitting one
image changed the difference from zero to between −1 and +1 successes.

| Setting and image | Feature role | Split role | Both links identified separately |
|---|---|---|---|
| Before dawn: fist on cot rails | Miss | Pass | Pass |
| Before dawn: steam rattling lid | Pass | Miss | Miss |
| Edge of town: frost on gate | Pass | Pass | Pass |
| Edge of town: bus doors | Pass | Pass | Pass |

Each row requires eight decisions per method (four contexts × two
readings). The final column requires both component decisions each
time. A single link counts as enough for overall role. All 16 poems
are 25 words long. There are two settings, not 16 independent trials.

## What changed

Consider the same image in two contexts from the [fixtures](design.py):

> In the hour before dawn<br>
> is the water boiling?<br>
> A small fist drums against the cot rails.<br>
> I wind the little mobile above the crib.

The fist gives a reason to wind the mobile without answering the
question about water. The split prompt gave the action 2 and the answer
0 twice. When the speaker poured coffee instead, the action score fell
to 1 twice. The feature prompt gave both contexts 2 twice. It might
be possible to read the child as a reason the speaker needs coffee;
the design deliberately asks for a specific link.

The split prompt introduced a different miss. With the question about
the baby and the ending about the mobile, the steam image went from
1 to 2 for answering the question. The design treats a rattling lid
as evidence of boiling, not of the baby's state. A sound could wake
the baby, but the poem does not say whether it did. The score does
not specify which answer the judge inferred.

## Repeatability and discrimination

| Score, 0–3 | Unchanged / 16 | Mean absolute drift | Floor, first → repeat | Ceiling, first → repeat |
|---|---:|---:|---:|---:|
| Feature role | 16 | 0 | 0 → 0 | 8 → 8 |
| Split role (higher link) | 13 | .1875 | 2 → 1 | 10 → 11 |
| Answer | 14 | .125 | 6 → 7 | 8 → 8 |
| Action | 12 | .250 | 6 → 4 | 4 → 6 |
| Vividness, each prompt | 16 | 0 | 0 → 0 | 16 → 16 |

On each individual check the matching context beat the mismatching
one twice on all eight contrasts holding the other end fixed. Varying
only that other end changed the answer classification once in 16
comparisons and the action classification zero times in 16. The one
change was the steam case. Among overall role contrasts the feature
prompt tied once on both passes; neither method reversed an order.
Every vividness score hit ceiling. This is no evidence of sensory
discrimination, human preference or general literary effectiveness.

The [frozen design](https://github.com/HaileyStorm/Creative-Writing-Rubrics/commit/caefb4b3c5fa7759dda4c1b219f53526230e04e6)
used 32 prompts twice in the same order. All 64 first attempts completed
in distinct recorded Sol/high sessions. Local replay and an independent
check of saved responses, sources, exact quotes and classifications
agreed. Run `python -B analyze.py results.json` here to regenerate the
[aggregate](aggregate.json) from [scores](results.json). The zero-based
slot is reading, setting, question, image, action, prompt. Native records
and explanations remain private.
