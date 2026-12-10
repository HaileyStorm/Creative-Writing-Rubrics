# Holistic threshold use in two development cohorts

Saved CWR judgments used the same four holistic threshold IDs very differently in two selected studies. Among 51 PsychDepth short stories, the higher three thresholds never received YES. Among 11 on006648 poems, the second threshold received YES for all 11, the third for 10 and the fourth for one. These are descriptive model-output counts, not a comparison of literary quality.

| Threshold | PsychDepth short fiction (n=51) | on006648 poetry (n=11) |
| --- | ---: | ---: |
| Functional | 49 YES, 2 NO | 11 YES, 0 NO |
| Effective | 0 YES, 51 NO | 11 YES, 0 NO |
| Keepworthy | 0 YES, 51 NO | 10 YES, 1 NO |
| Exceptional | 0 YES, 51 NO | 1 YES, 10 NO |

The fiction group comprises the 51 current-runtime cases in the [PsychDepth reader study](../hbq-psychdepth-reader-alignment-v1/README.md). The poetry group comprises 11 completed cases from an already-open development sample of [on006648](https://ww2.nemar.org/dataset/on006648); the first of 12 selected poems is excluded after a failed attempt. Fiction uses saved raw verdicts and poetry uses score-report effective verdicts; the poetry source reports zero changes between those states.

The cohorts differ in source, form, text, context, rubric bundle, neighboring questions, runtime and sample size. A direct comparison of one retained prompt from each cohort found all four threshold question payloads identical and the general judging instructions identical apart from artifact/bundle identity, but the surrounding batches had five different question IDs on each side. This two-prompt observation does not establish uniformity across all cases. It does not explain the difference or establish that form, prompting or any other factor caused it. Neither cohort is unused confirmation; model judgments do not establish human validity, and no promotion or scoring change follows.

## Reproduction and limitations

`compare.py` reads two precomputed aggregate files, verifies their exact SHA-256 hashes, and prints state counts. The [fiction aggregate](../hbq-psychdepth-reader-alignment-v1/holistic-threshold-patterns-v1.json) is public; the poetry aggregate and original individual results remain local. Consequently the public repository alone cannot reproduce the poetry counts or independently authenticate the saved model calls. The aggregate-only report contains no poem or story text, individual judgments, prompts, or human ratings.

```text
python compare.py --fiction <fiction-aggregate.json> --poetry <local-poetry-aggregate.json>
```

The sources are snapshots, not a prospective matched-form experiment. The observed counts suggest a controlled comparison with matched contexts, question batches and inputs as a next diagnostic; they are not evidence that either cohort or any particular verdict is right or wrong.
