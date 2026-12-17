# Poetry imagery: confidence projection and peer reference

The [matched individual-reader analysis](../hbq-poetry-confidence-individual-readers-20261217/README.md)
reports the same 27 poems and 51 readers. On 11,769 strict reader–poem-pair
slots, the confidence projection's equal-reader credit is 0.6004, versus
0.6443 for the mean of the other readers who rated both poems. The difference
is −0.0439. The peer reference agrees, ties or opposes on 7,555, 169 and
4,045 slots; the corresponding projection counts are 7,011, 62 and 4,696.

A post-hoc 4,000-draw joint reader-and-poem reweighting gives a 95% percentile
range of [−0.1043, +0.0057] for confidence minus peer; no draw was undefined.
It holds the original eligible slots, model predictions and peer means fixed.
It does not recompute peer means in each draw or capture all source, reader or
model uncertainty. The peer prediction combines 43–50 other readers, not one,
and is not a human ceiling. The projection was selected after seeing this
development cohort, and its model-reported confidence is not calibrated.
These observations do not establish independent confirmation, literary-quality
improvement or a reason to promote the candidate.

The [protocol](PROTOCOL.md) and `aggregate.json` contain the method and exact
values. No new reader judgments or model calls were made. Reproduction requires
previously retained private study files and historical helpers; none is included
here. On the original host, with Python and NumPy installed:

```text
python analyze.py --study-root <retained-poetry-study-directory> \
  --visualization-root <retained-visualization-root> \
  --confidence-aggregate <retained-confidence-aggregate.json> \
  --output <new-output.json>
```

The script creates its output only if absent. The retained output SHA-256 is
`cd0d03a0ec8464b47cba7b895a10955ff351416577b9fa296701a76c0549711b`.
