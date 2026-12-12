# Stable disagreement across batch sizes

This is a post-hoc recount of the public [five-repeat, one-story batching study](../the-part-that-arrives-first-repeatability/). It compares the same 178 criterion IDs in its 24-leaf and single-batch arms. It uses saved historical GPT-5.6 Sol judgments, not new model calls or a human reference.

Of the 178 criteria, 143 returned the same state in all five runs **within each arm**. In 142 the two arms had the same state; one was stable but different across arms: `core.voice_and_stylistic_identity.project_fidelity` was `NOT_APPLICABLE` in all five 24-leaf runs and `CANNOT_ASSESS` in all five single-batch runs. Five criteria had different modal states across arms, including that one.

The original run notes in both arms say that no established project voice or comparison was supplied. The two labels have different scoring semantics: the current scorer removes `NOT_APPLICABLE` from the applicable weight and retains `CANNOT_ASSESS` as unassessed weight. This is a concrete example of stable judgments leaving an applicability decision unresolved; it does not by itself identify the correct historical label or establish its historical score effect. The criterion's current text is conditional on an established voice being supplied, but this recount does not prove identical historical prompt instructions or that batch size alone caused the difference.

## Scoring sensitivity

A separate current-scorer replay reproduced the saved final-score bounds, weighted coverage, status and hard-gate status for all ten runs. Changing only this criterion from its saved state to the other state left the observed score and `SCORED` status unchanged in all ten hypothetical replays. For the 24-leaf runs, replacing `NOT_APPLICABLE` with `CANNOT_ASSESS` lowered reported coverage by 0.0096 and the lower score bound by approximately 0.955 points. For the single-batch runs, the reverse change raised coverage by 0.0095–0.0096 and the lower bound by 0.895–0.955 points. Upper bounds remained unchanged in nine runs and fell by 0.0606 in one. These are differences in rounded report values; bounds are not confidence intervals.

The [replay script](impact.py) checks the saved headline values before the hypothetical change and records its source and input hashes in [impact.json](impact.json). To reproduce from this checkout, run `python evaluation-results/hbq-batch-stable-disagreement-v1/impact.py . impact.json`. This is a counterfactual on existing public judgments, not a newly admitted judgment, a historical executable attestation, or evidence that either label is correct. Other input fields and judgments remain unchanged.

The originally paired repetition numbers agree on 824 of 890 criterion-pairs (92.58%). Comparing each of the five runs in one arm with all five in the other yields 4,110 agreements in 4,450 criterion-pairs (92.36%). The latter reuses the same ten runs 25 times per criterion: it is a descriptive pairing sensitivity, not 4,450 independent observations or a confidence interval. The one story, five runs, and post-result selection do not establish population repeatability, literary correctness, human alignment, or a general preference for either batch size.

To regenerate from this checkout:

```sh
python evaluation-results/hbq-batch-stable-disagreement-v1/analyze.py \
  evaluation-results/the-part-that-arrives-first-repeatability/results result.json
```

The script validates matching question membership and checks the published leaf summary against each original verdict file before counting. The output records the SHA-256 of every input. It reads public verdicts and emits aggregate counts plus the already-public example ID; it does not authenticate the original runtime or alter historical scores.
