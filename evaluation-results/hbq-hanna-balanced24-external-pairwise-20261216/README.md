# HANNA: historical pairwise evaluators on 22 matched development pairs

On 22 of 24 previously studied same-prompt story pairs, several saved GPT-3.5 and Gemini pairwise configurations agreed with the six-dimension reader composite more often than the two saved direct-scoring approaches. The differences are uncertain: all paired bootstrap intervals include zero. This is a retrospective comparison of different models and judging formats, not a test of the canonical CWR rubric or an independent confirmation.

Each pair receives one point for agreement with the reader composite, half a point for a tie and zero for the opposite ordering. The composite sums the six equally weighted reader-rating dimensions. **All rows use the same 22 pairs, 44 stories and 22 strict reader orderings.** Two additional planned pairs lack retrieved historical evaluator records; no missing outcomes are imputed.

| Method | Agree / tie / opposite | Pair credit | Difference vs direct baseline | 95% paired interval for difference |
| --- | ---: | ---: | ---: | ---: |
| Direct six-dimension baseline | 11 / 4 / 7 | 0.591 | — | — |
| Direct child20 | 10 / 0 / 12 | 0.455 | −0.136 | [−0.341, 0.091] |
| GPT-3.5 direct | 15 / unavailable / 7 | 0.682 | +0.091 | [−0.182, 0.364] |
| GPT-3.5 analyze-rate | 16 / unavailable / 6 | 0.727 | +0.136 | [−0.114, 0.386] |
| GPT-3.5 rate-explain | 13 / unavailable / 9 | 0.591 | 0.000 | [−0.273, 0.318] |
| Gemini Pro score-only | 16 / unavailable / 6 | 0.727 | +0.136 | [−0.091, 0.364] |
| Gemini Pro analyze-rate | 13 / unavailable / 9 | 0.591 | 0.000 | [−0.250, 0.273] |
| Gemini Pro rate-explain | 16 / unavailable / 6 | 0.727 | +0.136 | [−0.114, 0.386] |

The external source reports binary outcomes and describes randomly breaking score ties, so the apparent absence of ties in its stored labels cannot measure the underlying models' tie rate. Its ordinal outcomes have no comparable score floor or ceiling. For the two direct approaches, the six-score sum has a possible range of 0–30. Among the 44 matched stories, baseline spans 2.5–12 and child20 spans 6.7–14; neither reaches either endpoint or the upper 10% (27–30). Baseline has 2/44 at or below 3, and child20 0/44. These are composite distributions, not per-dimension saturation rates.

The full original panel had 24 strict pairs: baseline agreed/tied/opposed on 11/5/8 (credit 0.5625) and child20 on 11/0/13 (0.4583). The 22-pair subset gives 11/4/7 and 10/0/12 respectively; comparisons must use the matched subset above. The original reader composite and the external dataset's binary human direction agree on all 22 matched pairs.

The 95% intervals resample the 22 prompt pairs together 3,000 times; they describe uncertainty from this small set of pairs, not independent reader ratings, model reruns, or all possible stories. The six evaluator variants share underlying data and some may share model generations; they are not independent replications. The source authors describe evaluating both presentation orders, but saved labels alone do not attest the exact underlying execution or story bytes. Matching uses the exact source prompt and generator identifiers, with a source-wide check that each selected prompt/generator identifies one original story. The two direct approaches use saved scalar responses on individual stories, whereas the external methods judge pairs using different models and prompts; the contrast cannot isolate any one cause.

This panel and its reference values have already been opened and used for development. It is not an unused reference set, a held-out release result, a population estimate, or evidence that the canonical rubric improved. The [previous HANNA external comparison](../hbq-hanna-external-evaluators-20261215/README.md) directly includes CWR but has only two strict matched pairs; it is a different panel and should not be merged into this table. The [interim competitor summary](../competitor-interim-20261214/README.md) presents other datasets and methods separately.

## Sources and reproduction

- Original HANNA annotations and previously saved panel judgments, as bound by the pinned local research receipts.
- [HANNA-LLMEval saved evaluator dataset](https://huggingface.co/datasets/bay-calibration-llm-evaluators/hanna-annotated-latest) and its [paper](https://arxiv.org/abs/2411.04424). No new evaluator inference was made.
- [Aggregate and source commitments](aggregate.json); [selective local analysis](analyze.py).

The analyzer requires the retained private selection, matched source-record files, prior validated local inputs and freeze; it publishes no story text, prompts, individual judgments or reader scores. Run it with `--visual-root`, `--research-root`, `--freeze-file` and an unused `--output`. It verifies the 48 selected source identities, the original panel's retained request/terminal bindings and all 24 original pair counts before tallying the matched subset. Exact retained source record hashes are in the aggregate; compare the generated output against its SHA-256. Availability of private inputs is required for reproduction and is not implied for outside readers.
