# Repetition-aware coherence: reserved ROC follow-up

The repetition-aware direct judge did **not** meet its predeclared primary practical screen. On the crowd panel its equal-context pair credit exceeded the original direct judge by 0.044, below the required 0.05. The separately reported in-house difference was −0.010. These results do not establish that the prompt has no value, and do not support promotion.

The candidate, comparator, source selection and analysis were fixed before opening the selected released coherence values. Each panel contains eight six-story contexts: four selected for high repeated-four-token-window frequency and four chosen by a fixed hash from the remaining eligible contexts. Both panels use the same Next Chapter study but different ROC contexts; the separate earlier development results were already known. Known examples were excluded, yet other exposure, training overlap, original reader presentation and the aggregation of the released scalar remain unknown. Crowd and in-house are source labels, not a claim of expert assessment.

| Panel | Matched cases | Strict / planned pairs | Reader ties | Seven-leaf CWR | Original direct | Repetition-aware direct | Lower repetition | Shorter |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crowd | 48/48 | 103/120 | 17 | 0.6505 | 0.6604 | 0.7044 | 0.5480 | 0.4563 |
| In-house | 48/48 | 106/120 | 14 | 0.7339 | 0.7865 | 0.7768 | 0.4993 | 0.6518 |

Credit is averaged equally across contexts after assigning 1 for agreement, 0.5 for a prediction tie and 0 for reversal; equal reference scalars are excluded. Pairs reuse stories, and these are not independent reader votes. The seven-leaf domain is a partial proxy for the source coherence question, not a full CWR score. The shorter and lower-repetition controls use the same matched texts. The two direct conditions differ in their full prompt and requested output, not just one isolated rule.

| Panel and stratum | Strict pairs | Original direct | Repetition-aware | Difference |
| --- | ---: | ---: | ---: | ---: |
| Crowd: High repetition | 50/60 | 0.6412 | 0.7054 | +0.0641 |
| Crowd: Remaining hash-selected | 53/60 | 0.6796 | 0.7034 | +0.0238 |
| In-house: High repetition | 54/60 | 0.7649 | 0.7634 | -0.0015 |
| In-house: Remaining hash-selected | 52/60 | 0.8080 | 0.7903 | -0.0177 |

Each stratum has four contexts and 24 cases. The predeclared primary screen required at least six qualifying crowd contexts and a candidate-minus-direct gain of at least 0.05: coverage was met, but the observed gain was +0.04397. A 10,000-draw paired-context bootstrap gives a descriptive 95% interval of [−0.0313, +0.1231] for that gain and [−0.0370, +0.0149] in-house. These intervals are unstable with eight selected contexts and do not resolve source exposure, shared readers or construct differences.

On the strict crowd pairs, CWR tied 53/103, original direct 43/103 and the candidate 46/103; in-house they tied 33/106, 28/106 and 30/106. Among the same 48 crowd stories, 32 CWR, 25 original and 25 revised scores were at the top of their respective scales; in-house the counts were 28, 20 and 22. No scores were at the exact or 10%-near floor. The CWR scale is 0–100 and the direct scales are 1–5; the top 10% contains the same counts here. These are scale-use statistics, not direct measures of correctness.

All 288 logical judgments completed locally, and their saved native receipts were replayed before the 96 selected scalar values were projected. A separately written exact-Fraction recount checked the matched partitions, both strata and equal-context credits. This evidence does not establish backend identity, exact physical transmission count, source-reader independence or the original display. The 96-story [aggregate](aggregate-v1.json) and [independent recount](independent-recount-v1.json) contain summaries only. With the retained private study directory, `python recount.py PRIVATE_STUDY_DIR` reproduces the latter after checking its frozen hashes. It reads the selected private inputs and reference values in memory but emits only aggregates; it does not independently replay native receipts or the bootstrap. No story, individual model score, rationale or reader value is published.

The original [development screen](../hbq-loop-aware-coherence-20261214/README.md) and [pre-reference protocol](../hbq-loop-aware-coherence-20261214/FOLLOW-UP-PROTOCOL.md) remain available. No canonical rubric or release decision changed.

## Post-hoc confidence-based scoring comparison

A separately defined confidence projection of the **same seven saved CWR verdicts** was included in the prediction freeze before the selected reference scalars were read. The decision to compare it on this ROC panel was made after the primary result, so this is a post-hoc secondary analysis. It uses each reported confidence as if it were the probability that the binary answer is correct, then averages those values with criterion weights over assessed criteria. That assumption is not established calibration, and this projection is not the canonical score.

| Population | Cases / strict pairs | Canonical | Confidence projection | Original direct | Repetition-aware direct |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crowd | 48/48, 103/120 | 0.6505 | 0.7942 | 0.6604 | 0.7044 |
| In-house | 48/48, 106/120 | 0.7339 | 0.8231 | 0.7865 | 0.7768 |

The point estimates use the same matched cases and equal-context half-tie credit as the primary table. On the 103 strict crowd pairs, canonical tied 53; the projection resolved 52 of those ties, agreeing with the released scalar direction on 40 and opposing it on 12. On 106 in-house pairs, it resolved 31 of 33 canonical ties, agreeing on 25 and opposing on six. No strict canonical ordering reversed on these pairs. Pair counts reuse stories and do not constitute independent votes.

| Population | Projection − canonical | Projection − original direct | Projection − repetition-aware |
| --- | ---: | ---: | ---: |
| Crowd | +0.1436 [+0.0530, +0.2614] | +0.1337 [+0.0089, +0.2758] | +0.0898 [+0.0252, +0.1580] |
| In-house | +0.0893 [+0.0231, +0.1648] | +0.0367 [-0.0141, +0.0903] | +0.0463 [-0.0193, +0.1062] |

Brackets are descriptive 95% paired-context bootstrap intervals from 10,000 resamples. They reflect only eight selected contexts per panel, not population uncertainty or reader-sampling variability. The analysis was chosen after observing the primary results and involves multiple comparisons. Four contexts per panel were deliberately repetition-enriched; the remaining four were hash-selected from the eligible remainder. See the [aggregate](confidence-posthoc-v2.json) for stratum results and [independent recount](confidence-recount-v1.json) for exact overall credits and tie-resolution counts.

The projection had no exact scale endpoints, but 29/48 crowd and 27/48 in-house scores lay within the upper 10% of its 0–1 range. The original CWR score had 32/48 and 28/48 at or near its 100-point maximum. Changing scale does not establish absolute calibration. Same-source exposure, unknown reader-scalar aggregation and display, differing model prompts and constructs, and shared observations limit interpretation. The encouraging ranking result motivates a properly frozen prospective comparison; it does not promote a scoring rule.

`python confidence_posthoc.py --study-root PRIVATE_STUDY_DIR --output NEW_FILE.json` reproduces the aggregate from exact retained prediction/reference/plan/primary-aggregate hashes. It reads private scores and references, emits aggregates only and does not itself replay the native receipts. The source listing may have Git-normalized line endings; frozen inputs and historical originals remain local.
