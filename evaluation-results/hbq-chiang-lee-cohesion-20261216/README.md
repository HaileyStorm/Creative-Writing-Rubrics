# Chiang–Lee cohesion: matched development comparison

The direct-first CWR tie-break did **not** meet its prospective improvement screen. On 20 informative within-prompt pairs, direct cohesion, the seven-leaf canonical score, and direct followed by the CWR confidence projection each agreed with the three-teacher mean on 19 and disagreed on one. The candidate changed none of the 24 complete pair orderings: direct produced no ties for it to break. This narrow, source-exposure-qualified result does not validate full CWR or support promoting the candidate.

| Method | Agree | Tie | Disagree | Pair credit |
| --- | ---: | ---: | ---: | ---: |
| Seven-leaf CWR canonical | 19 | 0 | 1 | 0.95 |
| Direct 1–5 cohesion | 19 | 0 | 1 | 0.95 |
| Direct, CWR projection on ties | 19 | 0 | 1 | 0.95 |
| More whitespace-delimited words | 8 | 0 | 12 | 0.40 |

The 24 planned prompt groups each contained two scored fragments. All 48 fragments and all 96 scoring arms completed; four groups tied on the three-teacher mean and are excluded from the 20 strict-reference comparisons. No pair was missing and no selected reference triplet was invalid. Pair credit awards one for agreement, half for a model tie and zero for opposition. Candidate minus direct was 0.00, below the prespecified +0.02 threshold; candidate minus length was +0.55. A 2,000-draw paired prompt-group bootstrap gives [0.00, 0.00] for candidate minus direct and [0.30, 0.75] versus length. These conditional intervals do not account for shared teachers, source selection, exposure or broader population uncertainty.

On the same 48 fragments, canonical CWR had 13 exact floors and 21 exact ceilings on its 0–100 scale; direct had no floors and 20 ceilings on 1–5. The CWR confidence projection had no exact endpoints, but 13 values in the bottom 10% and 21 in the top 10%. The canonical endpoint counts are also its near-endpoint counts; the direct ceiling counts are also its near-ceiling counts. Direct had four distinct scores, canonical 13, projection 46. These are a selected cohesion module and different scales, not calibrated full-system scores.

## Shared-error diagnostic

On the same 20 strict teacher-mean pairs, direct and canonical CWR chose the same ordering every time: both agreed on 19 and both opposed the teacher mean on the same one. Direct and word count disagreed on 11/20. This post-hoc overlap rules out an error-complementarity gain from combining direct and canonical on these pairs, but does not establish why they agreed or whether they would agree on a different cohort. Four teacher-mean ties remain outside this diagnostic. Reproduce aggregate counts with `python error_overlap.py <private-study-directory>` using the retained, hash-checked predictions and references.

## Design and limits

The public mixed-order replication data accompanying [Chiang and Lee (2023)](https://aclanthology.org/2023.acl-long.870/) include ratings by three ESL-certified teachers. We selected 24 exactly-two-story prompt groups by a fixed salted prompt hash, before interpreting selected rating values. Five known displayed example groups and exact matches to the pinned HANNA inputs were excluded. The selected texts were assessed without the prompt, matching the study's stated cohesion-stage context; this does not establish identical full experimental conditions. The seven-leaf and direct judgments used the current-account Sol/high, tools-disabled, single-attempt collection path. Retained local receipts were replayed before the selected cohesion ratings were projected; that replay is not independent authentication of the backend.

A **post-hoc** source-label check found that all 24 selected pairs contain one source-labeled human-written and one source-labeled generated fragment. The direct score favored the source-labeled human fragment in all 24; the teacher mean favored it in 19, favored the generated fragment in one, and tied in four. These are source labels and descriptive associations, not an authorship classifier validation or causal explanation. They limit this cohort's ability to test finer distinctions within source type. The selected pairs share raters, and WritingPrompts overlap, prior examples, possible model training exposure and story rights limit independence. This is development evidence, not a pristine holdout or confirmation of general creative-writing quality.

The [aggregate](aggregate-v1.json) contains no stories or individual scores. The [independent recount](recount.py) accepts the two locally retained private prediction/reference files, validates their committed hashes, and emits only aggregate counts. Run `python recount.py <private-study-directory>`. The original analyzer is retained locally; the public recount independently checks the pair partitions and candidate's zero changed orderings, not the bootstrap. Private texts, reference ratings and individual predictions are not redistributed.

Source: [public replication repository](https://github.com/d223302/LLM-Evaluation/tree/bcf03aecd619bbae5f2ab8d7f074502e98640cf5), `human_eval_result.json` SHA-256 `1b1ab35d1c39f58f5d74676d8c879b00cb435941c0e20c09f088017896825089`. Frozen prediction SHA-256 `01d9e84738c5a9626be2092ced2b5b61385f6efee8916068d8b0c75bcc86753a`; selected reference projection `40f0337ba1f084a003c06cbae41cb1998d4354da48cfc4309b1214c69e4eaed0`. The fixed analysis plan was prepared before these selected reference values were read. Published aggregates preserve the negative screen; no old held request was retried.
