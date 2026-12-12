# Paired comparison bounds for normalized reader preferences

These opt-in functions summarize already-normalized pairwise reader ballots and prediction directions. `compare_normalized_v1.analyze(cases)` returns majority and ballot-level credit; v2 preserves those fields and adds candidate-minus-baseline credit and broad missing-pair bounds. V3 preserves the v2 statistics and adds bounds constrained by already known prediction directions. See [the v3 note](PAIRED_CONTRAST_V3.md) for the assumptions.

Each case is a dictionary with a unique string `case`, a nonempty `source_set`, `baseline_direction`, `candidate_direction` and `length_direction` from `A`, `B`, `TIE`, `UNAVAILABLE`, a reconciled `direct_status` defined in v1, and a list of normalized `ballots` from `A`, `B`, `UNSURE`, `INVALID`, `MISSING`. All A/B directions must refer to the same frozen side mapping. The majority requires at least two votes for a side and more votes for it than the other side.

These functions do not load or validate any source dataset, bind predictions to a study, authenticate a model or establish human-reference provenance. No real research inputs or results are included. The structural bounds are conditional on the specified possible completions, are not confidence intervals, and do not establish human validation or an improved rubric.

For a panel known to assign no more than three readers per case,
`compare_normalized_v4.analyze(cases)` retains the v3 statistics and rejects
more than three ballot records for any case. `MISSING` is a ballot record when
used as a known absent slot; do not infer it for unknown readers. This variant
uses the same majority and completion assumptions as v3. It does not verify
reader identities, duplicate voters, actual assignment counts, or source
provenance. V1–V3 remain available unchanged.
