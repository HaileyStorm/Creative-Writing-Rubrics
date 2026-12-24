# Can a visual word lookup find a marked description?

**Yes, within mixed sentences in this book.** On eight chapters of
*The Wonderful Wizard of Oz*, the word with the highest Lancaster
visual rating fell inside a human-marked visual description with
**.719 hit credit** [.667, .775]. Uniform selection among matched
words earned .542. This is an independent source test of a
[secondary VILD finding](../vild-image-localization-v1/README.md).
It supports a word-location aid, not grading imagery or deciding
whether a sentence contains a visual description.

[Freeze at fd6a0a2](https://github.com/HaileyStorm/Creative-Writing-Rubrics/commit/fd6a0a2fc03da24e4251a7ff0d13dca7be167152)
committed all predictions before the annotation files were opened.
The [prespecified screen](PROTOCOL.md) passed, narrowly against general
sensory strength. The paired advantage over that control was .0512
[.0010, .1003]. It was positive in six of eight chapters; omitting one
chapter at a time gave .0350 to .0687. The other three primary gaps
were positive in all eight chapters. These ranges do not establish
performance across books, readers, languages or genres.

| Word selection | Annotator 1 | Annotator 2 | Mean | Visual minus method [95% range] |
|---|---:|---:|---:|---:|
| Highest visual strength | .735 | .703 | .719 | — |
| General perceptual strength | .684 | .653 | .668 | +.051 [.001, .100] |
| Nearest center | .601 | .602 | .602 | +.118 [.065, .175] |
| Longest word | .503 | .473 | .488 | +.231 [.182, .280] |
| Random matched word | .543 | .542 | .542 | +.177 [.126, .221] |
| Last matched word | .485 | .501 | .493 | +.226 [.134, .301] |
| Three-word sensory window | .580 | .581 | .581 | +.139 [.069, .193] |
| Five-word sensory window | .561 | .572 | .566 | +.153 [.074, .211] |

All methods searched the same matched words; a tied maximum splits
credit equally (28 and 22 visual ties). Average within chapter and
annotator, then equally over both. Paired ranges resample the eight
chapters 10,000 times. These are deterministic choices, not repeat
grading. No calibrated rating scale or floor/ceiling applies.

| Of 916 lines | Eligible | Unmarked | Fully marked | No tokens | Lost unmarked side to vocabulary gaps |
|---|---:|---:|---:|---:|---:|
| Annotator 1 | 451 | 369 | 86 | 8 | 2 |
| Annotator 2 | 359 | 473 | 75 | 8 | 1 |

The norms cover 14,692/15,949 tokens. All 1,217 annotated segments
matched the source text. Only fully included words counted (11 and
16 partial overlaps excluded from the marked set). Both annotators
marked 5,430 tokens, only one marked 2,823, and neither marked 7,696.
Raw agreement was .823; marked intersection over union was .658.
The panels overlap and are not 810 independent sentences.

Use [the sources cited in the protocol](PROTOCOL.md) and the original
[archive](https://vdlang.github.io/downloads/vdl_release_R20190521.zip).
Run `python -B freeze.py ZIP NORMS_CSV` to check [the manifest](manifest.json),
then `python -B analyze.py ZIP NORMS_CSV` for [the aggregate](result.json).
A separate offset-set and decimal recount verified the chapter counts,
annotator estimates and all four primary intervals. No VILD reserve,
Brown samples or additional annotators were used.

The [opt-in application lookup](../../docs/visual-anchor.md) reproduced
all 916 frozen visual selections and offsets, including 45 tied maxima
and 19 lines without a matched word. These counts precede selection by
either annotator. Run `python -B check_anchors.py ZIP NORMS_CSV` in this
directory from the source checkout; no annotation files are read.

## Unfiltered use

**Start with a description the reader has already identified.** In this
post-result audit the lookup suggested a word on 897 of 916 lines, but
only 393 lines contained any word marked by both annotators. All 393
retained at least one such word in the matched vocabulary. The other
504 lines with suggestions could never earn joint credit.

| Selection | Neither | One only | Both | Visual minus method, both [95%] | Tied lines |
|---|---:|---:|---:|---:|---:|
| Visual | .449 | .195 | .356 | — | 45 |
| Sensory | .481 | .178 | .341 | +.016 [−.010, .039] | 47 |
| Rarest in chapter | .551 | .153 | .297 | +.060 [.029, .089] | 517 |
| Random matched | .553 | .161 | .286 | +.071 [.046, .096] | 880 |

The joint advantage over sensory strength was positive in five of eight
chapters. On just the 469 lines where their winning sets differed, the
gap was +.026 [−.026, .073]. Neither comparison establishes a reliable
advantage over sensory strength. Lack of agreement need not mean a word
is wrong. The .719 figure above conditions on mixed sentences separately
for each annotator; it is not the probability of a joint hit in open use.

All methods share the 897 lines with a match; the other 19 are abstentions.
Split one unit of credit equally among tied words, count annotators covering
the entire word, then average within chapter and equally across chapters.
Random splits credit across all matched words. Rarity counts case-folded
tokens throughout that chapter. Intervals use the same 10,000 paired
chapter draws as above. This is a new question on opened labels, not
independent confirmation or repeated grading. Run
`python -B deployment.py ZIP NORMS_CSV` for [the aggregate](deployment.json).
