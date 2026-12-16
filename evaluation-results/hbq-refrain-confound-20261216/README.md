# Repetition-function diagnostic with a lexical counterexample

The targeted pairwise judge selected the passage designed to change a repeated phrase's role or consequence in **both presentation orders for all four new pairs**. The existing seven-question economy module, scoring each passage separately, favored the intended changing-function passage in two pairs and tied two; six of its eight scores were at the 100/100 ceiling.

One pair reverses the shortcut observed in the preceding study: the intended changing-function passage has **more**, rather than less, repeated four-word text. On that pair the paired judge favored the intended changing-function passage in both orders, the economy scores tied, and a rule choosing less repeated text picked the other passage. Across all four pairs, that simple lexical rule picked the intended changing-function passage three times and the other once.

| Method | Intended changing-function passage favored | Tie | Other or order-dependent |
| --- | ---: | ---: | ---: |
| Economy module, separate scores | 2 | 2 | 0 |
| Targeted paired question, both orders agree | 4 | 0 | 0 |
| Lower repeated-four-word-window fraction | 3 | 0 | 1 |

All 16 planned judgments completed, with saved native receipts replayed before the aggregate was computed. The counterexample shows that less repetition did not fully explain the paired judge's choices on these inputs; **one counterexample cannot show how the judge will behave generally**. The other three pairs still favor the same answer as the lexical shortcut, and passage wording, direct-versus-paired presentation, and the question itself differ between methods.

These are four AI-authored constructed pairs, selected and labeled by the experimenter after the preceding result—not human ratings or independent confirmation. A separate agent reviewed the eight opaque passages before grading, agreed with the intended changing/stable classifications, and noted plausible artistic uses of stable repetition. The paired question asks about changing role or consequence, not overall quality. Repetition can be effective without a change in plot, and no default scoring change follows.

The [frozen protocol](PROTOCOL.md) and [aggregate](aggregate.json) specify coverage, endpoint counts and limits. The [analyzer](analyze.py) reproduces the aggregate from separately retained private plans, inputs and verified predictions; it requires `--study-dir`, both prediction hashes and an unused `--output`. Individual model responses and passage text are not published here. See the [preceding three-pair comparison](../hbq-refrain-pairwise-20261216/README.md) for the original lexical confound. Stronger evidence would require a larger, more balanced set with independent human judgments and tests on natural writing.
