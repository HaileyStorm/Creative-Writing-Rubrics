# Pairwise tabletop playability: same-source development

The two-order pairwise judge earned **0.833** expert-ordering credit on 12
usable pairs, versus **0.792** for the saved direct rating and **0.833** for
the source author's index. Its +0.042 difference from direct was below the
predeclared +0.05 screen. This small, previously exposed development test does
not establish a general improvement or justify promoting a candidate.

The experiment reused 34 AI-generated backstories with all previous model
scores and an author index from the [earlier study](../hbq-ludic-table-entry-20261216/README.md).
The two incomplete earlier cases were excluded, including the held candidate.
Case selection and pairing used earlier case order and model availability,
not expert values, but the same expert references had already been examined.
The first 17 eligible cases were paired with the next 17 in order. A new
current-account Sol/high judge compared each pair in both presentation orders
for tabletop usability, with tools disabled. It saw the two backstories, not
the expert ratings or the previous scores. This is a different prompt and
response format from the saved single-backstory methods.

All 34 judgments completed and their saved native receipts were replayed. Of
17 planned pairs, 14 had the same strict choice in both orders and three
reversed. Four lacked two eligible expert means and one had an expert-mean
tie, leaving **12 common strict-reference pairs**. Credit is 1 for agreeing
with the expert-mean direction, 0 for opposing it, and 0.5 for a model tie or
presentation-order disagreement. The experts provided individual scalar
ratings, not direct pairwise votes.

| Method | Agree | Tie | Oppose | Pair credit |
| --- | ---: | ---: | ---: | ---: |
| New pairwise judge | 9 | 2 | 1 | 0.833 |
| Saved direct playability | 8 | 3 | 1 | 0.792 |
| Saved nine-leaf CWR | 6 | 3 | 3 | 0.625 |
| Saved choice-and-hook candidate | 1 | 11 | 0 | 0.542 |
| Source author index | 10 | 0 | 2 | 0.833 |
| Word count | 7 | 0 | 5 | 0.583 |

The fixed exploratory screen required at least ten strict common pairs,
pairwise credit at least 0.05 above direct, no more than 0.03 below the author
index, and above word count. Only the direct comparison missed its threshold.
A 2,000-draw paired-pair bootstrap for pairwise minus direct was approximately
[-0.083, +0.167]. It conditions on the selected disjoint pairs and expert
means and does not resample experts. Only two usable pairs were from the same
generator; pairwise credit was 0.25, direct 0.50 and author index 1.00 there.
Those two pairs do not support a subgroup conclusion.

These results share source, cases, and potentially experts with prior
development, and model training exposure is unknown. The pairwise judge and
single-score comparators evaluate related but different tasks; assigning half
credit to reversals is a convention rather than a measured tie. The outcome is
not independent confirmation, calibration, or a general literary-quality
result. No canonical scoring rule changes. The original process joined with
exit code zero; local receipt replay does not establish a single physical
network transmission per request. Earlier held requests remain unchanged.

The [aggregate](aggregate.json) includes partitions, missingness, order
reversals, same-generator counts and bootstrap ranges. The [analyzer](analyze.py)
reproduces it from separately retained private study and prior-result files,
using `--study-root`, `--prior-root`, `--freeze-sha256` and `--output`. The
prediction freeze is SHA-256
`60f72c78a6086ac71ae22274ba7aea207d9e7ef3a36e41be12acb2399d6066fc`.
A separate recount reproduced all six strict-pair partitions and classified
all 17 presentation-order outcomes; it did not independently verify the
bootstrap. No story, individual prediction or expert rating is published.
