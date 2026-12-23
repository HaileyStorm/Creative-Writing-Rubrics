# Frozen second-source imagery and appeal comparison

The [11-poem finding](../hbq-poetry-vividness-pilot-20261214/README.md#do-the-scores-separate-imagery-from-aesthetic-appeal)
suggests the six-question confidence projection might track imagery
better than direct vividness when mean reader imagery and appeal
rankings oppose one another, but worse when they agree. Test that
direction **once** on all 25 Chaudhuri poems. This is a secondary
development test. Model scores, vividness outcomes and source summaries
were already exposed. The existing local projector selected vividness
only. No guarantee of prior blindness to appeal or independent readers.

Use the original [prediction and workbook pins](reader_level_v1.py),
and original saved criterion weights: confidence for YES and its
complement for NO, excluding unassessed leaves. Use exact fractions.
Include the canonical six-question score, direct vividness and frozen
word count. No new grading, score fitting, item selection or substitution.
There is no corresponding direct appeal judgment. Do not infer literary
effectiveness from whole-poem appeal.

In the pinned workbook use participant A, poem B, vividness H and
aesthetic appeal D only. As before, exclude both rows of every duplicated
key, keep numeric integer 1–7 singleton ratings, require at least 80
valid ratings per dimension per poem, and check the original vividness
means. No imputation. Exclude pairs tied or missing on either mean.
Score strict reader orders with 1/½/0 for agreement/tie/opposition.

Primary: confidence minus direct imagery credit on opposite pairs,
on agreeing pairs, and the first difference minus the second. Report
a directional replication only if both strata have ≥10 pairs and the
two differences are strictly positive then negative. Report uncertainty
separately; no promotion. Describe overall credit on both axes, ties,
and the largest number of opposing pairs sharing a poem. Secondary:
on the same reader's strict opposing pairs, give pooled and equal-reader
imagery credit; report missing and tied slots.

Draw 5,000 paired multinomial bootstrap replicates (NumPy default RNG,
seed 5457, readers then poems, independently with replacement). Keep
both dimensions together, recompute both means, coverage, strict orders
and strata each time. Give 2.5th and 97.5th percentiles over defined
draws, separately count undefined results. No additional outcome fields,
new references or post-result revisions to this test.
