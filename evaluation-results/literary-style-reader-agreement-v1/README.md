# Reader agreement on novel-excerpt style similarity

This exploratory analysis reuses existing human judgments from corpus 3 of Sterman et al.'s [Style Similarity Dataset](https://github.com/style-dataset/style-dataset/tree/db25ca2a2099534d919f05b40cac99c7c10db408), described in their [CHI 2020 paper](https://ssterman.web.illinois.edu/assets/pdfs/interacting_with_literary_style.pdf). Readers chose which of two excerpts was closer in style to a third. These are judgments of **style similarity**, not story quality or professional expert ratings. The 56 local excerpts came from contemporary book previews; this report does not redistribute them.

In the released filtered file, 11,090 non-golden rows map by exact text to 1,680 ordered triplets, each with 5–8 rows. Among these triplets, 151 had unanimous choices, 1,405 had a non-unanimous majority, and 124 were tied. Of 31,330 within-triplet pairs of choices, 17,534 matched: pooled pair agreement **0.5597**. Giving each triplet equal weight gives **0.5598**. The two-choice task includes chance agreement; these figures are not accuracy, a human ceiling, or proof that any model agrees with people. Reused passages and workers create dependence. The released filter, incentives, selected corpus and prior exposure limit generalization.

The repository README reports 11,089 corpus-3 good-faith judgments. The checked archive contains 11,090 rows whose documented golden flag is false; the one-row difference is unexplained. Its other 2,963 true-flag rows are excluded. The excerpt IDs in the documented fields did not directly match the excerpt-file IDs; the source join used exact text and does not authenticate the original annotator display. The first rows were accidentally displayed during preliminary structure inspection, and full source rows were decoded locally. This is development analysis, not an untouched confirmation set.

## Reproduce locally

At pinned commit `db25ca2a2099534d919f05b40cac99c7c10db408`, obtain `excerpts_and_metadata/excerpts_corpus_3.csv` and save it locally as `excerpts-corpus-3.csv` (SHA-256 `1413d9f643326a5fd663d44dae24269cafbdc4969949d205cc59f0b6026fe4d5`). Obtain `cleaned_data/cleaned_rows_anonymized_corpus_3.csv.zip` as `cleaned-corpus-3.zip` (SHA-256 `53acb993f7fbe507646a35bd302c41a82d5f18b0058898792869e4f19e84b4f3`). Run `python corpus3_text_join_v2.py` then `python corpus3_reader_agreement_v1.py` in the directory containing those files. Both verify pinned Git blob identities and create aggregate JSON outputs exclusively. Do not commit the downloaded excerpts, worker rows, or individual judgments; redistribution rights for the source book text have not been established. The analysis does not train a judge, collect new labels, or use CWR model predictions.

## Fixed character-trigram baseline

On these same 1,680 triplets, a simple untrained baseline casefolds each passage, collapses whitespace, counts overlapping character trigrams including spaces, and chooses whichever candidate has the higher cosine similarity to the anchor. It matched 5,887 of 11,090 recorded individual choices (0.5308 pooled; equal-triplet mean 0.5308). Among the 1,556 triplets with a non-tied human majority, it matched 840 and differed on 716 (0.5398); 124 human-tied triplets were excluded from that majority comparison. The baseline produced no exact numerical ties here.

This is a fixed descriptive baseline on prior-exposed development data, not an evaluation of CWR or a trained reproduction of the paper's model. Shared vocabulary and subject matter can affect character overlap, and workers and excerpts recur. The reader-to-reader pair agreement above has a different denominator and should not be directly interpreted as a model accuracy ceiling. Neither statistic is chance-corrected or establishes population performance. After generating the source-join and reader-agreement outputs as above, run `python corpus3_char_trigram_baseline_v1.py` to reproduce the aggregate baseline; source text and individual choices stay local.

## Can cadence distinguish the closer style?

**Do not advance the [cadence profile](CADENCE.md).** It earned .541
against individual choices, below the .55 screen. It did not reliably
beat character trigrams, word overlap or always picking the first
candidate. Counting boundary types alone did slightly better.

| Method | Equal-triplet credit | Cadence minus method [anchor range] | Majority credit | Prediction ties |
|---|---:|---:|---:|---:|
| Boundary type × preceding word count bin | .541 | — | .580 | 0 |
| Boundary type only | .546 | −.005 [−.017, .007] | .587 | 0 |
| Word count bins only | .532 | +.009 [−.002, .021] | .565 | 0 |
| Cadence without line breaks | .515 | +.026 [.014, .038] | .529 | 0 |
| Character trigrams | .531 | +.011 [−.009, .029] | .540 | 0 |
| Word-set Jaccard | .524 | +.017 [−.002, .036] | .539 | 2 |
| Closest word count | .487 | +.055 [.036, .074] | .480 | 82 |
| First candidate | .531 | +.011 [−.007, .029] | .555 | 0 |
| Second candidate | .469 | +.072 [.053, .092] | .445 | 0 |
| Always tie | .500 | +.041 [.026, .056] | .500 | 1,680 |

All methods covered 1,680 triplets. Majority credit excludes 124 reader
ties; prediction ties earn half. Where cadence opposed word overlap
(849 triplets), its credit was .517. Removing line breaks reversed 256
decisions, retaining 1,424. This may capture layout or dialogue as well
as rhythm. It is input sensitivity, not repeat grading. These are fixed
comparisons, without a bounded quality scale or repeated model judgments.
The ranges resample 56 reference excerpts 10,000 times and do not model
reuse of workers or candidate texts.

On the [invented revisions](../hbq-voice-preservation-v1/PROTOCOL.md)
cadence got 10/12 intended orders right, word overlap 6/12 and trigrams
5/12. **Closest length got 11 right and tied once** despite performing
below chance on the novel panel. The synthetic edits were balanced on
word overlap, not length. Success there cannot isolate sensitivity to
voice. No live judgment data entered this analysis. Neither panel
measures whether a revision helped a writer.

Run [cadence.py](cadence.py) with a directory containing the two pinned
files above. A separate segmentation and normalized-vector recount
matched both cadence estimates and all 256 reversals. The [aggregate](cadence.json)
includes pooled credit, position counts and all controls.

## Does a different reference change the same reader's choice?

**Better agreement on individual choices did not mean better detection
of switches.** At fixed candidate order, cadence matched .545 of the
two choices per comparison versus .511 for trigrams. But when readers
switched, cadence followed 39/177 switches (22.0%) and went the other
way on 28. Character trigrams followed 41 (23.2%) and opposed 22.

We matched pairs of triplets with the same two candidate excerpts and
different references. Of 435 fixed-order comparisons, 190 shared at
least one worker ID. They yielded 370 shared-reader slots across 150
candidate pairs. In 177 slots the reader chose a different candidate;
in 193 the reader stayed. These are not 370 independent people or
repeated judgments of identical material.

| Fixed order | Followed / opposed switch | Tie on either / stayed when reader switched | Switched when reader stayed / 193 | Net switch | Both choices' mean credit |
|---|---:|---:|---:|---:|---:|
| Cadence | 39 / 28 | 0 / 110 | 69 | .062 | .545 |
| Trigrams | 41 / 22 | 0 / 114 | 72 | .107 | .511 |
| Word-set overlap | 32 / 25 | 0 / 120 | 70 | .040 | .535 |
| Closest length | 25 / 38 | 10 / 104 | 64 | −.073 | .460 |
| Always first | 0 / 0 | 0 / 177 | 0 | .000 | .531 |

Net is (followed minus opposed) divided by all reader switches. Cadence
minus trigrams was −.045 [−.097, −.006] omitting each of the 56 excerpts
from all roles in turn. Giving equal weight to each of the 95 candidate
pairs with switches yielded .058 for cadence and .108 for trigrams.
The ranges are deletion checks, not population intervals.

**Swapping candidates changes the interpretation.** Of 448 comparisons
with both a new reference and exchanged positions, 185 had a shared
worker, yielding 385 slots across 147 candidate pairs. Readers switched
in 175. Always picking first followed 99 and opposed 76, but switched
on all 210 reader stays too. Cadence followed 46 and opposed 37,
versus 33 and 33 for trigrams. Their net gap changed sign to +.051
[.000, .133]. Changing both factors cannot isolate a position effect.
Five same-reference comparisons were excluded throughout.

Use [crossover.py](crossover.py) with the same private directory for
the [aggregate](crossover.json) and [design](CROSSOVER.md). A separate
worker-first recount matched both panels' 20 method credits and switch
counts. These deterministic comparisons are neither human revision
preferences nor tests of the live voice prompts.

## Do other readers switch the same way?

There is a modest shared signal when only the reference changes.
Of 190 fixed-order comparisons with a shared reader, 92 had at least
two readers who each answered both questions (272 of 370 slots).
Across 329 unordered reader pairings, both switched the same way in
52, opposite ways in 30, and only one switched in 159. Both stayed
with the same candidate in 51 and with different candidates in 37.

For each switching reader, count each eligible peer once. This gives
323 directed comparisons (2 × 82 + 159). Score a switch in the same
direction +1, opposite −1, no strict switch 0. Apply the identical
weights to controls, counting a tied prediction as no strict switch.

| Fixed order | Follow / oppose / other | Net per switch |
|---|---:|---:|
| Another reader | 104 / 60 / 159 | .136 |
| Character trigrams | 70 / 40 / 213 | .093 |
| Cadence | 84 / 60 / 179 | .074 |
| Closest length | 43 / 64 / 216 | −.065 |
| Always first | 0 / 0 / 323 | .000 |

The peer net ranged from .105 to .181 deleting one excerpt at a time.
Weighting matters: over **all** pairings, including stays, the net
was (52 − 30)/329 = .067, versus .138 weighting the 92 comparisons
equally. Readers, excerpts and questions recur. These are descriptive
sensitivities, not confidence intervals or a human ceiling.

When display order also changed, always choosing first earned .172
versus .214 for peers and −.025 for trigrams (355 directed cases).
Keep fixed order primary for any test of reference sensitivity. This
is inter-reader agreement on changed inputs, not repeat grading. The
[voice test](../hbq-voice-crossover-v1/README.md) concerns revisions
of one original; unrelated excerpts require a distinct style question.
No voice-model results are inferred here.

Run `python peer_switch.py SOURCE_DIRECTORY` for the
[aggregate](peer-switch.json) using the same two pinned files above.

## Anchor reuse sensitivity

All 1,680 triplets use 56 anchor excerpts, with 30 triplets per anchor. As a post-hoc descriptive sensitivity check, we resampled those 56 anchors with replacement 10,000 times (seed 20261210), retaining all judgments for each selected anchor. The middle 95% of resampled values ranged from **0.5166 to 0.5449** for baseline agreement with individual choices and **0.5506 to 0.5690** for reader-pair agreement. These have different denominators and are not directly comparable. They are not confidence intervals: the excerpts are a selected finite set, and the resampling does not model candidate reuse, repeated workers, books, filtering or population sampling.

The pooled choice counts were 5,899 for the first candidate and 5,191 for the second. Their position-coded marginal frequencies imply 0.5020 chance agreement under a simple independent-choice calculation and an adjusted pair coefficient of 0.1157. That arithmetic is not a calibrated chance model, human accuracy or ceiling. After producing the earlier aggregate files, run `python corpus3_anchor_sensitivity_v2.py` for this check; its baseline source pin normalizes line endings for portability.
