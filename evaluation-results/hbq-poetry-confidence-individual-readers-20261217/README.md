# Confidence projection against individual poetry readers

On the previously examined on006648 poetry panel, a post-hoc projection of
six CWR image-leaf verdicts agreed more often with individual readers than
the canonical binary score. Its advantage over a direct vividness question
is uncertain. This is a development sensitivity on an already exposed cohort,
not independent confirmation or a reason to promote the projection.

The analysis uses the same 27 poems and 51 behavioral readers as the
[earlier individual-reader comparison](../hbq-poetry-sensory-reader-20261216/README.md#agreement-with-individual-readers).
Each eligible pair is worth 1 for matching an individual reader's ordering,
0.5 for a model tie and 0 for opposition. Equal-reader credit averages each
reader's credit; pooled credit weights readers by their eligible pair counts.

| Method | Agree | Model tie | Oppose | Pooled credit | Equal-reader credit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Canonical CWR image score | 741 | 10,818 | 210 | 0.5226 | 0.5231 |
| Confidence projection | 7,011 | 62 | 4,696 | 0.5984 | 0.6004 |
| Direct vividness | 4,912 | 3,422 | 3,435 | 0.5627 | 0.5610 |

All methods use the same 11,769 strict reader–poem-pair slots. Of 17,901
possible reader–pair slots, 1,014 lack at least one rating and 5,118 are
reader ties; no strict slot failed the existing peer-availability rule.
Reader ties are excluded, while model ties receive half credit. Slots share
poems and readers and are not independent observations.

The equal-reader difference is +0.0773 for confidence versus canonical and
+0.0394 versus direct. An exploratory 4,000-replicate joint reader-and-poem
bootstrap gives conditional percentile intervals of [+0.0139, +0.1415] and
[−0.0247, +0.1020], respectively; no replicate was undefined. It holds the
observed predictions and eligibility fixed. The interval against direct
includes zero; neither interval captures all selection, model or source
uncertainty. Model-reported confidence is not an established calibrated
probability. The projection was selected after seeing reader-mean results.

A further matched sensitivity compares the confidence projection with the
average of other readers who rated both poems. On the same 11,769 strict
reader–pair slots, the other-reader reference agrees/ties/opposes
7,555/169/4,045, with pooled credit 0.6491 and equal-reader credit 0.6443.
Confidence minus other readers is −0.0439 equal-reader credit; a post-hoc
4,000-draw joint reader-and-poem reweighting gives a conditional 95% range of
[−0.1043, +0.0057]. The other-reader prediction combines 43–50 readers,
not one, and is not a human ceiling. Its original means and eligibility remain
fixed in resampling, so the range does not include uncertainty in reconstructing
the peer reference or establish population performance. See the separate
[protocol and aggregate](../hbq-poetry-confidence-peer-20261217/PROTOCOL.md).

The retained historical inputs reproduce the earlier canonical and direct
reader-level aggregates and the confidence projection's 242/2/107
agree/tie/oppose reader-mean partition. No model call or new reader rating was
used for this analysis. Presentation and construct differences, shared
readers, selection and earlier exposure limit generalization; this is not
evidence of repeatability, revision utility or human validation.

The frozen [protocol](PROTOCOL.md), aggregate and analysis script are included.
Reproduction requires the private, previously retained study and native-result
files and pinned historical helper scripts; these are not published. On the
original host with those files available, the following was checked with
Python and NumPy 2.5.2. Some pinned historical helpers retain their original
host-path assumptions, so the arguments alone do not guarantee portability.

```text
python analyze.py --study-root <retained-poetry-study-directory> \
  --visualization-root <retained-visualization-root> --output <new-output.json>
```

The output is created only if absent. The saved aggregate SHA-256 is
`91594dac20c45bbef045a9dcdb17d1d22ffc48d5aee9f9d61b80aeda663e6e7e`;
the packaged script reproduced those exact bytes on the retained inputs.
