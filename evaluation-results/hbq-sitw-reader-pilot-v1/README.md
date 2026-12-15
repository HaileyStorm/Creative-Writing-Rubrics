# Reader comparison on 18 short stories

In this small development sample, CWR's within-prompt pair credit for reader liking was **0.667**, compared with **0.593** for a direct evaluator and **0.687** for word count. These values are equally weighted averages across five prompt groups, not the fraction correct across all pairs. They do not establish a general ranking of the methods.

The selected texts come from the [Stories in the Wild study](https://aclanthology.org/2020.nuse-1.6/) and its [author-released data](https://gist.github.com/talaugust/edc87a274ae6dcedf43774a8d9e91bb4). We selected 18 stories across the feasible prompt and writing-setup strata without interpreting the rating values. Each retained story has two released rating rows with distinct assignment and rater labels. Those labels do not independently authenticate people or their exact presentation, and readers may recur across stories. The reference CSV had already been decoded in a tool process before predictions were frozen, so this is exposure-qualified development evidence, not an unused confirmation set.

The original locally recorded Sol/high run completed and its process joined. It produced 18 direct responses and 17 CWR scores; the remaining CWR report was provisional. CWR used a short-story bundle; the direct evaluator returned separate 1–7 ratings for the four reported reader dimensions. Word count is a simple deterministic control. The candidate is a separately computed fixed-verdict ladder projection: it changed no verdicts and matched all 17 available baseline scores, with the same one unavailable score. It is not an additional model vote or an independent candidate test.

For each prompt group, we compare pairs of selected stories only when their reader means differ and all three methods have predictions. A prediction tie receives half credit. We average the credit of groups with evaluable pairs equally, including the one group with only one evaluable pair. Different axes have different sets of evaluable pairs and groups:

| Reader dimension | CWR | Direct | Word count | Evaluable pairs | Groups |
| --- | ---: | ---: | ---: | ---: | ---: |
| Liking | 0.667 | 0.593 | 0.687 | 20 | 5 |
| Coherence | 0.438 | 0.302 | 0.333 | 19 | 4 |
| Creativity | 0.767 | 0.763 | 0.760 | 21 | 5 |
| Grammaticality | 0.880 | 0.570 | 0.660 | 18 | 5 |

Each dimension starts with 25 planned within-prompt pairs. For liking, two are reference ties and three lack a common prediction, leaving 20. In the released liking rows, the two labels are identical for four stories and differ for 14; this is a descriptive check, not an inter-rater reliability coefficient. Pair observations share stories, prompts and possibly readers. The CWR overall score is not a direct measure of each separate reader dimension; the direct and CWR scales differ in granularity, and their ties should not be read as equal precision. Selection, missingness, source encoding and unverified reader presentation limit interpretation. No confidence interval, general quality claim, causal explanation or promotion follows.

`aggregate.json` contains aggregate results and input commitments only. `reproduce.py` runs the same analysis using separately retained private prediction freezes and the exact author ratings CSV; it does not distribute individual stories, judgments or ratings. For example:

```text
python reproduce.py --study-root <private-study-directory> --freeze-sha256 d006098e1ce8faae6d04381f70e4fc203c48a6db88c4060f597226efd0e6453f --candidate-freeze-sha256 d9f5dc584335018af381cef5c15cefa92e1d3cd2edb662f68d7eb516b0dc747f --reference <private-ratings.csv> --output <new-local-output.json>
```

The program verifies the exact source bytes and writes a new aggregate. Those bytes and local freezes do not independently authenticate the provider backend, the physical number of transmissions or human presentation. The original reference release did not state a dataset license in the inspected README; the source CSV stays local. The published aggregate does not create new human labels.

## Prompt-group sensitivity

As a post-hoc stability check, we omitted each evaluable prompt group in turn and recalculated the equally weighted difference in pair credit (CWR minus the comparator). For reader liking, CWR minus direct ranged from **+0.042 to +0.092** across the five omissions. CWR minus word count ranged from **−0.108 to +0.175**: it was negative in four omissions and positive in one, compared with −0.020 on all five groups. Thus the sign of that comparison depends on which group is included. On creativity, the CWR-minus-direct difference likewise changed sign across the five omissions (−0.121 to +0.108). The [aggregate sensitivity file](group-sensitivity.json) reports the other dimensions and comparisons.

These ranges are descriptive leave-one-group-out results, not confidence intervals, independent replications, or evidence that one method is generally better. They omit an entire group at a time; groups have different pair counts, one liking group has only one evaluable pair, and remaining pairs share stories and may share readers. Coherence has four evaluable groups; the other dimensions have five. The original group means and missingness are unchanged. This check was chosen after viewing the pilot results and adds no judgments or ratings.

`group_sensitivity.py` takes the exact private aggregate analysis produced by `reproduce.py` and creates a new aggregate file, without reading stories or individual ratings. For example:

```text
python group_sensitivity.py <private-analysis.json> <new-sensitivity.json>
```

The script checks the original aggregate's SHA-256, group outcome counts and saved mean credits. It emits only overall differences and ranges across omissions, without individual prompt-group names or reference values.

## Why the ladder projection did not change this pilot

A provider-free recount of the saved verdicts found one four-threshold ladder in each of the 18 compiled story evaluations. Its 72 raw threshold verdicts were 17 YES and 55 NO; none was CANNOT_ASSESS or NOT_APPLICABLE. No higher threshold was YES after a lower NO, and no higher YES followed an unavailable lower threshold. Accordingly, the frozen projection had no state changes to apply in this sample. These are recorded judge states, not proof that the questions were correctly judged or that the candidate cannot matter on other material. The recount does not add a model vote or independent confirmation.

## Pair-weighted sensitivity

The original results give every evaluable prompt group equal weight. As a post-hoc alternative, the following credits give each evaluable pair equal weight; larger or less-missing groups therefore contribute more. Both summaries use the same pairs and assign half credit to prediction ties.

| Reader dimension | Evaluable pairs | CWR | Direct | Word count |
| --- | ---: | ---: | ---: | ---: |
| Liking | 20 | 0.650 | 0.550 | 0.700 |
| Coherence | 19 | 0.474 | 0.316 | 0.421 |
| Creativity | 21 | 0.667 | 0.786 | 0.714 |
| Grammaticality | 18 | 0.833 | 0.750 | 0.611 |

On liking the ordering remains the same, with word count ahead of CWR by 0.050 rather than 0.020. On creativity the direct evaluator is ahead under pair weighting, while CWR had a narrow lead under equal-group weighting. These are different descriptive estimands, not an estimate that one method generally wins. Pairs share stories and prompts and may share readers; this selected, previously exposed sample is too small to establish a population ranking or candidate improvement.

`pair-weighting-v1.json` contains only aggregate outcome counts and credits. Run `python pair_weighting.py <private-analysis.json> <new-output.json>` to reproduce it from the retained, hash-bound analysis. The script reads saved group outcome counts; it does not reopen individual ratings or judgments, replay provider receipts, or establish reader identity.
## Sensitivity to the saved reader ratings

The liking comparison averages two saved ratings per story. Among the 20 original evaluable pairs, only seven retain their strict direction for every combination of the two saved ratings on each story. Twelve pairs can reverse and seven can tie; six can do both. On the seven stable pairs across three groups, equal-group credit is 0.667 for CWR, 0.667 for the direct evaluator and 0.583 for word count. This subset was identified after the original result.

For a second check, select one of each story's two saved ratings and use that same choice in all its pairs. Keep the original 20 pairs and five group weights fixed; a newly tied reference gives all methods half credit. Across all recorded row-choice combinations, CWR minus direct ranges from **−0.097 to +0.113**, and CWR minus word count from **−0.233 to +0.260**. The original mean-rating differences are +0.073 and −0.020. The two contrasts' extrema need not occur in the same choices.

These are exact finite stress ranges for this previously exposed development sample, not confidence intervals, independent reader panels, a human-reliability ceiling or a population ranking. Pairs share stories and prompts, readers may recur, and source labels do not establish reader identity or matching across stories. The result does not supply new ratings or show that one saved rating is preferable to the mean. [reference-choice.json](reference-choice.json) contains aggregate counts and source commitments only. To reproduce it from the separately retained private prediction freeze, original analysis and author ratings CSV, run `python reference_choice.py <private-study-directory> <new-output.json>`; the program verifies the source hashes and interprets only the selected stories' liking values. It does not authenticate provider behavior or reader presentation.

## Post-hoc effect-domain comparison

On these same previously examined stories, the saved 13-question effect-domain score had lower reader-order credit than full CWR on all four reported dimensions. It also trailed the direct creativity rating and word count on the creativity comparison. This is a small development result, not an independent test or evidence that effect-related criteria should be removed.

| Reader dimension | Strict pairs / planned | Groups | Full CWR | Effect domain | Direct | Word count |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Liking | 20 / 25 | 5 | 0.6667 | 0.4433 | 0.5933 | 0.6867 |
| Coherence | 19 / 25 | 4 | 0.4375 | 0.3854 | 0.3021 | 0.3333 |
| Creativity | 21 / 25 | 5 | 0.7667 | 0.4500 | 0.7633 | 0.7600 |
| Grammaticality | 18 / 25 | 5 | 0.8800 | 0.6800 | 0.5700 | 0.6600 |

These are equally weighted prompt-group credits on common strict-reference pairs; the planned 18 stories include one unavailable full CWR score, and reference ties and missing predictions are excluded as in the original analysis. The effect score divides the domain's saved observed points by its nominal ten points and does not include overall penalties. The 13 effect questions have the same model-facing question payloads and effective weights in the pinned comparison bundle and all 18 reconstructed story evaluations. Each reconstruction matches that evaluation's saved compiled-bundle and question-payload hashes. The first case also matches the complete question objects. This checks the saved configuration, not the surrounding story, instructions, whole bundle or actual provider behavior; those contexts differ or remain unverified. Full and effect scores come from the same full-rubric judgments; this is not a separately prompted effect-only judge.

Exhaustively resampling the five selected prompt groups gives a descriptive 95% range of **−0.700 to 0.000** for effect minus full on creativity and **−0.650 to +0.120** on liking. These are conditional sensitivities with only five groups and fixed reader means, not population confidence intervals. Two ratings per story, shared readers, selected prompts, original rating exposure and differing constructs limit inference. Creativity here is not the same target as originality in a separate study. This evidence weakens a general effect-only ranking hypothesis; it does not establish a causal mechanism or settle that separate originality question.

[Aggregate](effect-domain-v1.json) contains counts and source hashes, without individual predictions, ratings or prose. With the separately retained private study directory and pinned compiled reference bundle, `python -B effect_domain_comparison.py --study-root PRIVATE_DIR --reproducer reproduce.py --projector effect_domain_projection.py --bundle PRIVATE_COMPILED_BUNDLE --output NEW.json` reproduces the summary. `python -B effect_domain_recount.py --study-root PRIVATE_DIR --reproducer reproduce.py --aggregate NEW.json` independently recounts the effect pair directions and equal-group points, using the same original reference loader; it does not verify the bootstrap or independently authenticate the source or native execution.
