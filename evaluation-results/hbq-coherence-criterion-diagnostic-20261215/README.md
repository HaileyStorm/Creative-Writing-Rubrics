# Which coherence criteria distinguish these stories?

An exploratory replay of completed comparisons suggests a narrower
local-sequence signal is worth testing, but it does not establish that removing
criteria would improve CWR. The signal performed better than the full
confidence projection on some panels and worse on others. It was selected
after seeing the human references.

The original studies applied the same seven-question CWR comprehensibility
diagnostic to [49 CoheSentia stories](../hbq-cohesentia-coherence-20261215/README.md)
and [40 Plot-guided ROC stories](../hbq-plotguided-plausibility-20261215/README.md).
Their human references were, respectively, trained-rater holistic coherence
and five-reader mean plausibility. These are related but different constructs.
This replay uses those already saved seven-question judgments; it makes no new
model or human calls. The isolated local-sequence value is the existing
criterion's confidence for YES, or one minus its confidence for NO. It is not
a separately prompted one-question judge or an established calibrated
probability.

| Previously examined panel | Strict human-reference pairs | Seven-leaf canonical | Seven-leaf confidence projection | Local sequence alone | Direct judge |
| --- | ---: | ---: | ---: | ---: | ---: |
| CoheSentia | 815 / 1,176 | 0.8534 | 0.9018 | 0.8736 | 0.9141 |
| Plot-guided | 718 / 780 | 0.6581 | 0.8071 | 0.8454 | 0.7890 |

In a further replay of [Next Chapter](../hbq-nextchapter-coherence-20261214/README.md),
the crowd panel has 47/48 usable stories and 61 strict pairs across 12 contexts:
equal-context credits are 0.7611 canonical, 0.7833 full projection, 0.8028
local sequence and 0.7889 direct. The in-house panel has 48/48 stories and 68
strict pairs across 12 contexts: the respective credits are 0.7319, 0.7472,
0.6958 and 0.7639. These are averages over contexts rather than pooled-pair
credits, and the source's released scalar aggregation is unspecified. The
opposite direction across these panels is another reason not to treat the
Plot-guided result as a general advantage.

Values are ordering credit: a matching order earns 1, a model tie earns 0.5,
and an opposite order earns 0; reference ties are excluded. The CoheSentia
local-sequence partition is 704 correct / 16 tied / 95 opposite. The
Plot-guided partition is 547 / 120 / 51, against 563 / 33 / 122 for its full
projection and 439 / 255 / 24 for its direct judge. Tie rates and score
granularity therefore matter: a higher half-tie credit does not establish
fewer outright reversals or superiority for every use.

The replay also removes each of seven criteria in turn from the weighted
confidence projection, then renormalizes the rest. On CoheSentia, excluding
referents changes the credit from 0.9018 to 0.9067; on Plot-guided it changes
0.8071 to 0.8127. These small, post-hoc changes do not demonstrate that the
criterion is unnecessary. The conditional intentional-difficulty question was
YES or NO in 12/49 CoheSentia and 2/40 Plot-guided cases; the other cases were
N/A or cannot assess. Its conditional wording makes N/A plausible, so these
counts alone do not establish a defect. All seven isolated and excluded
variants, both CoheSentia reference types, and coverage appear in the
aggregates.

These are correlated, multiple exploratory comparisons on already opened
references, with pairs sharing stories and readers. The datasets' prior
exposure, shared annotators and source/display differences remain as described
in the original reports. The selected criterion is a hypothesis for a
separately frozen test on appropriate unused references, not independent
confirmation, a revised rubric, or a release decision. A shorter prompt may
change the judgment; this analysis cannot measure that effect or any savings.

[CoheSentia aggregate](aggregate.json) · [Plot-guided aggregate](plotguided.json)
· [Next Chapter aggregate](nextchapter.json) · [CoheSentia recount](recount.json)
· [Plot-guided recount](plotguided-recount.json).
The recounts independently verify the highlighted pair partitions and
intentional-difficulty state counts, not provider execution or every
alternative. The accompanying scripts reproduce these aggregate-only
outputs from the separately retained private study directories; preserve their
hash-bound input files and the sibling directory names referenced by the
scripts. No individual stories, reader values or model quotations are included.
