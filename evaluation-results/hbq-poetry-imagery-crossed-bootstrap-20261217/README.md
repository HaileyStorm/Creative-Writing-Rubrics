# Reader and poem resampling sensitivity

The original [individual-reader imagery comparison](../hbq-poetry-sensory-reader-20261216/README.md#agreement-with-individual-readers)
reported a reader-only bootstrap while holding the 27 poems fixed. We reweighted
both the 51 already observed behavioral readers and those 27 poems to examine
how much the direct-vividness versus CWR imagery difference depends on the
particular poems as well as readers. This is a post-hoc sensitivity, not a new
experiment.

The same 11,769 strict reader–poem-pair slots give an equal-reader ordering
credit of **56.10% for direct vividness** and **52.31% for CWR**, a difference
of **3.79 percentage points**. A 4,000-draw percentile bootstrap jointly
resampling readers and poems gives a difference interval of **−2.17 to +10.19
points**. The previously reported reader-only interval was +0.98 to +6.65
points; unlike that interval, this sensitivity varies the poems. The wider
range crosses zero and does not establish a population-level advantage.

For each draw, one poem resample is shared across all readers and both methods;
reader resampling is independent. A pair of distinct original poems is weighted
by the product of their sampled multiplicities. Reader ties and missing ratings
remain excluded. We compute each reader's agreement ratio first, then average
with reader multiplicities. All draws were defined; one draw omitted one sampled
reader unit because that reader had no strict pair after poem reweighting. The
fixed original eligibility mask includes the prior comparison's requirement of
at least two other readers for each pair. The other-reader comparator itself
was not recalculated under crossed resampling.

This resamples the observed axes with fixed model outputs and observed
missingness. It does not measure model reruns, resolve nonrandom missingness or
account for all shared authors, blocks, selection effects and prior exposure.
The poems and readers come from the same development source; this is not an
independent confirmation or a guaranteed population confidence interval.
No new grading or human ratings were collected.

[Aggregate](aggregate-v1.json) contains no poems or individual ratings.
With the retained private inputs and NumPy 2.4.2, [the analysis](analyze.py)
reproduces it using `python analyze.py --private-source <retained-study-path>
--output <new-output-file>`; it also needs the original project visualization
inputs identified by the script. Seed: `20261217`.
