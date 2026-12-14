# Image-domain development analysis on flattened poetry excerpts

The [original development study](../README.md) evaluated 12 short, flattened
poetic excerpts. All 12 complete-rubric scores were provisional. This
post-hoc analysis asks a narrower question: do the already-saved judgments in
the existing **image and language** domain have enough coverage to support a
descriptive comparison? It does not alter a verdict, calculate a new full
score, or establish a release candidate.

The six existing domain criteria include image concreteness and interaction,
diction, figurative language, compression and cliché. Their historical wording
and saved judgments remain unchanged; some can involve broader poetic context.
For each case we use the original scorer's observed domain score and apply the
original 0.88 coverage threshold to that domain as a **new, post-hoc diagnostic
rule**. Ten of 12 cases meet that rule, yielding 45 of 66 planned pairs. The
remaining 21 pairs lack an eligible image-domain value for at least one case.
The original 12 full-rubric results remain provisional.

On those same 45 pairs, excluding ties in the expert's rating on the named axis:

| Expert axis | Strict pairs | Image-domain match / oppose / tie | Direct-axis match / oppose / tie |
| --- | ---: | ---: | ---: |
| Emotion | 35 | 27 / 4 / 4 | 28 / 4 / 3 |
| Readability | 37 | 31 / 2 / 4 | 21 / 2 / 14 |

These are descriptive pair directions, with a predicted tie counted separately;
they are not independent votes. The direct judge was specifically asked for
emotion and readability, while image and language are different constructs. In
particular, the readability row has many direct-score ties; the raw match
counts are not a calibrated quality ranking. The same ten excerpts and a
single expert recur across pairs. The reference had already been opened during
earlier work, original presentation and lineation are uncertain, and the
selection and domain rule were made after observing the development study.
This is a hypothesis for a separately designed evaluation, not unused-reference
confirmation, evidence of a better rubric, or candidate promotion.

## Reproduction and privacy

`project.py` verifies the retained prediction freeze and compiled bundle,
checks each case-seal and saved-score hash, reproduces the image-domain
coverage and observed score from the original compiled weights, and creates a
private projection **before** `compare.py` reads the already-opened reference.
The source files and reference are not redistributed. The retained
`native-directories.json` records currently point to absolute local paths, so
the original private tree must remain available at those paths for exact replay.

```powershell
python project.py <private-deepspeare-source-dir> <new-private-projection.json>
python compare.py <new-private-projection.json> <private-selected-reference.json> <new-aggregate.json>
```

The [aggregate](aggregate.json) includes counts and input hashes only. These
scripts verify the retained file bindings and arithmetic; they do not
independently authenticate the original provider or validate expert ratings.
