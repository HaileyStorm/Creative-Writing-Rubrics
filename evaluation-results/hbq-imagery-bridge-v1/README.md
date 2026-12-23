# Can the judge explain how the image supports the inference?

The [same-object follow-up](../hbq-imagery-feature-v1/README.md)
found a repeatable distinction between details in four synthetic
contexts, with greater numeric drift than removal alone.

**Advance the contribution prompt to further testing only.** On four
fresh lines, asking what a particular sensory feature implies preserved
the intended ranking on both readings for **three**, versus **two**
when asking what removing the line would lose. The entire gain was on
one literal question. The metaphor comparisons did not improve.

Each line appeared in two poems. Positive gaps below mean a higher
contribution score (0–3) in the designed context than in the other
context. Both readings gave the same numbers. These are design
contrasts, not judgments of which poem human readers preferred.

| Fixed line | Intended → crossed context | Removal gap | Feature check gap |
|---|---|---:|---:|
| Foam climbing the ladder | Rising tide → burning loaf | +3 | +3 |
| Smoke from oven | Burning loaf → rising tide | 0 | +2 |
| Escaping steam | Keeping secrets → grief | 0 | 0 |
| Salt on sleeves | Grief → keeping secrets | +1 | +2 |

Oven smoke supports the inference that something is burning but does
not indicate whether the tide is rising. The feature check drew that
distinction on both passes. Steam escaping through a pinhole can suggest
both a secret leaking and grief under pressure. The remaining tie is a
defensible reading. Salt on sleeves suggests tears in the grief context,
but the source of the salt is not explicit.

Holding the context fixed and changing the line instead gave gaps
of +1, +2, 0, +1 for removal and +2, +3, +1, +1 for the feature check
(tide, loaf, secrets, grief). These reuse the same scores.

## Repeatability and coverage

All eight fresh poems had two scores per method per axis. No score
changed on repeat (mean and maximum absolute drift zero). Neither
method reversed a comparison, favored a crossed line over the intended
one or changed tie status. This left two persistent contribution ties
for removal and one for the feature check. Vividness tied throughout.

| Fresh arm | Role floor / ceiling, 16 grades | Vivid floor / ceiling, 16 grades | Vivid but minor, intended / crossed per pass |
|---|---:|---:|---:|
| Removal | 2 / 4 | 0 / 16 | 0 / 1 |
| Feature check | 2 / 6 | 0 / 16 | 0 / 3 |

The [screen](PROTOCOL.md) passed: 3/4 stable positive comparisons
across both blocks, more than removal, no intended contribution below
2 and no vividness change. But the constant maximum satisfies the
last requirement without discriminating at all. The more discriminating
role prompt actually hit the ceiling **more** often. With two dependent
blocks there is no useful population uncertainty estimate. Omitting the
literal block erases the advantage; omitting the metaphor block leaves
2/2 versus 1/2.

## Earlier examples, reported separately

On the [eight earlier poems](../hbq-imagery-swap-v1/README.md), the
feature check gave initials in wax a role of 3 for identifying a visitor
but 1 for wind direction, explicitly recognizing the missing connection.
Removal had given both 3. For milkweed, thread, initials and smoke,
same-line gaps went from 0, −1, 0, +1 to 0, 0, +2, +2. Same-context
gaps for release, repair, visitor and wind went from −1, 0, +1, 0 to
0, 0, +2, +2. Release and repair still supported contrasting readings.
All vividness scores were 3. Only the feature check marked crossed
images as vivid but minor (two versus zero; none intended). These
examples informed the new prompt; no repeated readings here.

## Reproduction and boundaries

The [design](design.py) gives the exact texts and prompts. Run
`python -B design.py` to print the plan digest and `python -B analyze.py`
to recount the [scores](results.json) and the earlier public comparison.
Slots are zero-based reading, block, context, line, then arm. Blocks
0–1 reuse earlier poems; 2–3 are new. Reason summaries above are
qualitative interpretations, not human ratings.

All 40 new current-account Sol/high sessions completed on the first
attempt. Private local receipt replay checked the 24 first and 16
repeat sessions. A separate recount matched the response projections
and verified 56 distinct session identifiers across the two studies.
These are same-judge repeats in fixed order, not inter-judge tests.
The public files omit reasons and private records. No reader data,
claim about general literary effectiveness or change to default scoring.
