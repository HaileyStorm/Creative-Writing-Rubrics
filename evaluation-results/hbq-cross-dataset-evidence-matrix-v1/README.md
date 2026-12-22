# Cross-dataset evaluation matrix: selected published evidence

This version collects selected **already published** CWR-related results so their populations, tasks, missingness and comparison methods are visible together. It is not a complete program census, a combined leaderboard or a release decision. Scores and metrics in different rows have different meanings; do not compare their magnitudes as if they were a common accuracy measure. Overlapping cohorts and analyses are identified below and must not be added as independent samples.

**Storyboard field correction:** The Storyboard source column named `WordCount` matches the decoded character length on all 47 examined preview rows; it did not match the whitespace word count on the 46 complete analysis stories. Earlier index versions retain the original `source_word_count` key and values for reproducibility. See the [corrected Storyboard report](../hbq-storyboard-exposed-controls-v1/README.md) before interpreting those values. This does not establish the original study's separate benchmark computation.

## Matched or same-panel comparisons

| Dataset and human reference | Form, endpoint and arm | Available / planned | Reported result | Important limit |
| --- | --- | --- | --- | --- |
| TTCW, creative-writing experts' binary criteria | 36 AI short stories, 12 plot groups; historical Sol baseline | 36 / 36 stories; 3 ballot slots × 14 criteria each | Expert-fraction Spearman **0.696**; within-plot concordance **0.833** | Three slots per story do not establish three consistently identified people across criteria; expert-target fraction is not an overall reader-preference score. |
| Same TTCW panel | Historical Sol, frozen Dryad-derived weight candidate | 36 / 36 | Spearman **0.624**; within-plot concordance **0.833** | Candidate minus baseline −0.072; the frozen candidate failed its original gain criterion. |
| Same TTCW panel | Historical Grok baseline | 36 / 36 | Spearman **0.748**; within-plot concordance **0.833** | Historical data, not a current Grok collection route. Five saved sessions were locally recovered without broker envelopes. |
| Same TTCW panel | Historical Grok, same frozen weight candidate | 36 / 36 | Spearman **0.690**; within-plot concordance **0.833** | Candidate minus baseline −0.058; the frozen candidate failed its original gain criterion. |
| PsychDepth, five recurring undergraduate readers | Model-written short stories; recorded Sol/high full CWR | 54 / 61 scores; 53 common with PDS | Pooled story-level Spearman **0.0987** on the common 53 | Pooled association is a post-hoc secondary measure; encoding and shared readers/premises matter. |
| Same PsychDepth panel | Recorded Sol/high single-model PDS adaptation | 53 / 61 scores, all common with CWR | Pooled story-level Spearman **0.4901** on the common 53 | The adaptation is not the original multi-persona system; neither correlation establishes a general advantage. |
| Poetry Assessment EEG, existing reader aesthetic-appeal ratings | English short poems; recorded Sol/high `poetry.general` CWR | 11 / 12 selected poems; 47–51 valid ratings per retained poem | Spearman with mean appeal **−0.270**; pair credit **0.436**; 10/11 scores at least 90/100 | One failed comparator case was excluded without replacement. Shared readers and inferred source encoding/block interpretation limit the result. |
| Same poetry panel | Direct 1–7 aesthetic-appeal evaluator | 11 / 12 selected poems | Spearman **+0.387**; pair credit **0.609**; 31/55 model pair ties | Its prompt and presentation differ from the human procedure and from CWR's broader construct. |
| [HANNA matched-ten development](../hbq-hanna-matched10-development-v1/README.md) | Same ten stories, saved Sol CWR and compact overall scores versus six reader dimensions | 10 / 12 selected stories; 7 / 8 prompt groups | Equal-group, equal-dimension normalized MAE: CWR **0.2623**, compact **0.3819**, fixed midpoint **0.1855**. | Exposed and availability-selected; overall model scores and six reference dimensions differ in construct and framing. Midpoint cannot rank stories. |
| Dryad, existing reader ratings | Selected short stories; historical Sol, Oregon and Grok-labeled reconstruction | 12 / 30 selected development stories have all three arms | Well-written Spearman **0.455 / 0.480 / 0.508** respectively; enjoyed **0.497 / 0.464 / 0.641** | Eighteen Grok reconstructions are provisional; reconstruction does not authenticate historical provider or context. |
| Same Dryad source, overlapping but different subset | Same three arms plus later HBQ | 10 stories / 45 pairs | Well-written Spearman **0.322 / 0.225 / 0.389 / −0.188** respectively | This is not an additional independent sample or the same 12-story comparison; the four methods used different historical conditions. |

TTCW's [source report](../hbq-human-alignment-ttcw-expert-v1/README.md) documents the original endpoint-specific bootstrap, score coverage and failed candidate. Its [reference-sensitivity supplement](../hbq-ttcw-expert-reference-sensitivity-v1/README.md) describes disagreement and deterministic ballot-removal envelopes, not a human ceiling. PsychDepth's original primary comparison covers 600 of 790 planned pair-reader slots: equal-premise PDS-minus-CWR agreement credit **+0.0556**, with missing-data completion bounds **−0.1746 to +0.2997**; those bounds are not confidence intervals. The [PsychDepth report](../hbq-psychdepth-reader-alignment-v1/README.md), [poetry report](../hbq-poetry-reader-alignment-v1/README.md), and [Dryad report](../hbq-dryad-matched-methods-development-v1/README.md) carry the original denominators, scope and qualifications. Pair credits assign half credit to applicable ties; their exact definitions and averaging differ by report.

## Later matched development studies

| Dataset and source reference | Scope and arms | Available / planned | Result | Important limit |
| --- | --- | --- | --- | --- |
| [Stories in the Wild](../hbq-sitw-reader-pilot-v1/README.md), released reader ratings | 18 selected stories; Sol/high CWR, fixed-verdict ladder, direct ratings and word count | 17 CWR and 18 direct scores; 20 common liking pairs across five prompt groups | Equal-group liking credit: CWR 0.667, direct 0.593, word count 0.687; the candidate changed no scores. | Previously exposed development data; groups, stories and possibly readers are dependent. Omitting one group changes the sign of CWR minus word count. |
| [WPB writing-prompt preferences](../hbq-wpb-seven-pair-development-v1/README.md), existing reader preference records | Sol/high CWR baseline, fixed-verdict ladder projection, direct pairwise and length | 7 / 7 selected pairs | Baseline and candidate each match 3/7, direct 4/7, length 6/7. | Exposed, selected development set; in a post-hoc strict report-comparability check six pairs are unavailable. Candidate shares baseline votes. |
| [NarraDetect](../hbq-narradetect-novel-pilot-v1/README.md), source-reported trained student coder fields | 12 novel excerpts, three selected CWR leaves and direct ratings | 28, 6 and 1 common evaluable coder/pair slots for agency, event and world; 90 planned each | CWR / direct mean credits: 0.500 / 0.696, 0.500 / 0.917, 1.000 / 1.000 respectively. | Leaves and source dimensions measure different constructs; CWR agency/event credits are all ties. The world result has one slot. Not whole-novel quality. |
| [Sigma](../hbq-sigma-human-passages-v1/README.md), source-labeled human ratings | 25 human-written passages, four selected CWR leaves and six direct ratings | 25 / 25 passages; 250 matched-label pair/reviewer slots per dimension | Coherence-related CWR / direct credit 0.512 / 0.626; the all-cross-review sensitivity gives 0.508 / 0.600. | Cross-passage reviewer-label identity is unverified, the two summaries estimate different quantities, and the CWR leaf differs from general coherence. Slots are dependent. |
| [Arabic poetry stopped pilot](../hbq-arabic-poetry-stopped-prefix-v1/README.md), two source-labeled readers | Arabic poems, Sol/high CWR and direct aesthetic appeal | 10 / 25 cases; 2 / 5 prompt groups | Equal-prompt CWR / direct credits: overall A 0.950 / 0.894, B 0.944 / 0.861; quality A 1.000 / 0.938, B 0.944 / 0.889. | Sequential, nonrandom stopped prefix; 30 / 50 planned pairs per axis missing. Reader identities and viewing conditions are not independently authenticated. |
| [Poetry sensory-reader study](../hbq-poetry-sensory-reader-20261216/README.md), on006648 reader imagery | on006648 poems; Sol/high six-leaf CWR image score, direct vividness, sensory specificity and word count | 27 poems; 351 strict reader-mean pairs | CWR 0.534, direct 0.610, sensory specificity 0.540, word count 0.540; the specificity screen failed. | Held-out-item development from an already studied source and potentially the same reader pool; CWR was at ceiling on 26 / 27 poems and is not an independent confirmation. |
| [Poetry imagery expansion](../hbq-poetry-imagery-expansion-20261221/README.md), on006648 follow-up | 28 poems; CWR image score, direct vividness, word count and a confidence secondary | 28 poems; 377 strict reader-mean pairs | CWR 0.512, direct 0.565, words 0.541; direct minus CWR was +0.053 with an interval including zero. Confidence scored 0.592 and met its secondary screen. | Same-source exposed development on the earlier source and reader pool; CWR was at ceiling on 27 / 28 poems, the executed instruction hash differed from the frozen plan pin, and no independent confirmation follows. |
| [Cardillo sentence imageability ablation](../cardillo-sentence-imageability-ablation-20261221/README.md), published sentence means | 44 matched literal / metaphor sentences; selective ablation versus direct 1-7 imageability and word count | 44 items; 940 strict reader-mean pairs | Ablation 0.652, direct 0.638, words 0.490; ablation minus direct was +0.013 and the exploratory screen failed. | Sentence-level development on published group means with a single qualitative reviewer; not an entire-poem result, editorial recommendation or independent human validation. |

These are small, exposed or exposure-uncertain development panels. Reference populations, scales, constructs and dependence differ; these results are not a pooled leaderboard or independent confirmation. Source reports retain the other dimensions, reference agreement, missingness and supplemental analyses.

## Mechanism studies without human-reference conclusions

| Study | Completed comparison | Finding | Important limit |
| --- | --- | --- | --- |
| [PsychDepth paired encoding probe](../hbq-psychdepth-paired-encoding-v1/README.md) | Three selected stories; recorded and alternative decoding, six saved requests | Cleanliness and typography changed NO to YES on 3/3 pairs; punctuation changed on 2/3. | The reader-facing encoding is unknown; this is a small development probe, not human alignment or a population effect. |
| [TTCW instruction comparison](../hbq-ttcw-calibration-matched-development-v1/README.md) | Four selected synthetic stories; original and calibrated instructions, 56 matched criterion positions | Four positions changed and 52 retained the same state. | No human labels; a single agent review is not independent human validation, and the original process exit was unavailable. |
| [Cross-form revision feedback](../hbq-revision-feedback-cross-form-v1/README.md) | Six selected synthetic roots across stories, poems and novel excerpts; 12 two-order comparisons and 12 selected-criterion assessments | Generic revision favored 3, CWR-guided 2, order-discordant 1; both revisions YES on the selected criterion for 5/6 roots. | Same-model judging and selected source defects; no human reference or clean causal attribution. |

These studies investigate possible mechanisms. Their counts overlap or differ in unit from the human-reference panels above and must not be added to them.

## Selected repeatability and batch evidence

These are saved model judgments, not new human references. The rows have different
models, cohorts and comparison units; their percentages are not a method ranking.
The same item and leaf contribute to multiple comparisons, so the pair counts are
not independent samples.

| Study | Scope | Saved finding | Important limit |
| --- | --- | --- | --- |
| [Historical leaf repeats](../hbq-historical-leaf-repeatability-v1/README.md) | Five repeats on six original and five later short stories, with 179 question positions each | Four-state pair agreement was **88.1%** in the original cohort and **90.5%** in the later cohort; 152/1,074 and 112/895 item-question subjects respectively contained both YES and NO. | The cohorts and rubric versions differ; the difference is not a version effect. The historical requested model was GPT-5.6 Sol/high, without independent backend attestation. |
| [P2 selected repeats](../hbq-p2-repeatability-pooled-20261115/README.md) | Three stories, 178 leaves each and three planned cycles | **1,480/1,554** observed within-story leaf/cycle pairs agreed; the 48 missing pair comparisons give full-plan logical bounds of **92.38%–95.38%**. | Three first-cycle packets remain held. The bounds are not confidence intervals and do not establish provider identity or correctness. |
| [TTCW selected repeats](../hbq-sol-ttcw-selected-repeats-20261026/README.md) | Two complete 178-leaf repeat banks; additional scalar and pair comparisons | **338/356** raw states agreed; 15 changed between YES and NO and three changed applicability. Exact saved evidence sets matched for **9/356** leaf pairs. | The evidence measure is exact text/set overlap, not semantic equivalence or proof of support. One complete reverse-order pair is insufficient to establish an order effect. |
| [One-story batch comparison](../hbq-batch-stable-disagreement-v1/README.md) | Five runs each with 24-leaf and single-batch arms, on the same 178 criteria | In **142/178** criteria, all five runs in each arm agreed on the same state; one more was stable within each arm but differed between arms. | This is one historical story and a post-hoc recount; differences cannot be attributed to batch size alone. |

Stable outputs do not establish human alignment, and disagreement does not by
itself identify the correct judgment. These studies do not supply the requested
full cross-model, cross-form, order and batch repeatability campaign.

## Frozen ladder development checks

| Existing cohort | Completed scope | Candidate comparison | Interpretation |
| --- | --- | --- | --- |
| [PsychDepth reader subset](../hbq-psychdepth-ladder-reader-development-v1/README.md) | 51 of 61 planned stories; 110 within-premise pairs and 550 of 790 planned pair-reader slots | The candidate projection changed no saved verdicts or scores; candidate and baseline share equal-premise credit **0.5457**. | This overlaps the 53-story primary comparison above; it is not another set of human judgments or an original candidate-runtime execution. |
| [Poetry reader subset](../hbq-poetry-ladder-development-v1/README.md) | 11 of 12 planned poems; 1,045 question positions | The candidate projection changed no saved verdicts or scores. | This is the same previously exposed poetry cohort, with one excluded case; it is not evidence that the candidate never changes other inputs. |
| [Fiction_Eval scale subset](../hbq-fiction-eval-scale-development-v1/README.md) | Three of 12 planned stories | The candidate projection changed no scores; the direct 1–5 comparator gave all three the same overall score. | Human ratings were not opened for this summary, and nine cases are absent; neither accuracy nor human alignment follows. |

The projections reuse existing verdicts on a pinned current-runtime bridge. They are not additional model judgments, independent confirmation, or grounds to promote a candidate. The cohorts overlap their linked development reports and must not be added as independent samples.

## Calibration and remaining coverage

| Dataset / arm | Held-out unit and scope | Finding | Limit |
| --- | --- | --- | --- |
| PsychDepth saved full-CWR scores | 51 stories, ten premise groups; existing five-reader quality composites | Leave-one-premise-out fitted monotone mapping MAE **0.5347** on the 1–5 scale; training-reference mean **0.5223**. [Report](../hbq-psychdepth-full-cwr-calibration-v1/README.md) | Previously examined development data; shared readers cross folds. Mapping is not deployed. |
| HANNA direct six-dimension model scores | 48 stories, 24 prompt groups; existing human means | Leave-one-group-out fitted offset MAE **0.6360** versus training-median **0.6296**. [Report](../hbq-hanna-group-heldout-calibration-v1/README.md) | Direct dimension judgments are not a full CWR rubric score; this overlaps prior development analysis. |

These tables do not yet provide the requested complete dataset × population × form × endpoint × arm matrix. In particular, this selected public view does not establish complete confidence, latency, token, repeatability, floor/ceiling, missingness or group-level interval measurements for every arm. Some source reports provide subsets of those fields; missing fields are **unreported**, not zero. No comparable professional-poet quality panel, completed full novel-level human-quality comparison, or prospective candidate improvement is established by these rows. Planned studies and scheduled jobs are not counted as completed results here.

The [Otherwise Phyllis whole-novel preparation](../hbq-phyllis-whole-novel-development-v1/README.md) is a provider-free source and segmentation dry run. It is not a completed human-reference comparison and is not counted in the tables above.

Do not interpret expert/source-label differences, simple text-feature controls, synthetic review or reader averages as interchangeable quality ground truth. A negative or uncertain result remains evidence; it does not promote the baseline or a candidate. Later work should extend this version with linked completed results and their original denominators rather than silently substituting new cohorts.

The selected structured summaries can be regenerated with `python evaluation-results/hbq-cross-dataset-evidence-matrix-v1/build_public_index.py` from the repository root. It reads seven published aggregate JSON files, records their SHA-256 hashes, and prints a selected machine-readable index. The poetry aggregate projects only values already reported in the linked poetry summary; omitted studies are not zeros. This tool does not regenerate the underlying analyses or the program's full request and leaf census.

The separately versioned `build_public_index_v2.py` retains the original index and adds six already-published aggregate sources: three candidate-development checks, both Storyboard control summaries, and the nine-domain PsychDepth sensitivity. Run it with Python from this checkout. The added populations overlap earlier rows; the expanded index remains selected, not a complete census or new judgments.

`build_public_index_v3.py` retains v2 and adds the matched-ten HANNA aggregate and four published repeatability and batch summaries. It accepts an optional `--evaluation-root` for an alternate complete report tree. These selected summaries overlap prior cohorts and do not constitute the program-wide request or leaf census.

`build_public_index_v4.py` retains v3 and includes the Storyboard length-field audit and correction. Prefer v4 when consuming that selected summary; the earlier versions retain their original field names and meanings for reproducibility.

`build_public_index_v5.py` retains v4 and links the published WPB, NarraDetect, Sigma and cross-form revision aggregates and their sensitivity summaries with source hashes. It does not combine their units or complete the program-wide matrix.


`build_public_index_v6.py` retains v5 and adds the stopped Arabic-poetry prefix, its separately denominated reader agreement, and NarraDetect direct-only availability sensitivity. The Arabic held request remains unresolved; these selected, overlapping summaries are not additional independent observations or a complete census.


`build_public_index_v7.py` retains v6 and adds the Stories in the Wild reader pilot and its post-hoc prompt-group sensitivity. It links the two public aggregates by their shared analysis commitment; the sources retain the original denominators, exposure and dependence limits. This adds no judgments and does not make the selected index a complete census.

`build_public_index_v8.py` retains v7 and adds the 27-poem on006648 sensory-reader aggregate, the 28-poem imagery expansion with its confidence secondary, and the Cardillo sentence-imageability ablation aggregate. It verifies each source policy, the shared 28-poem plan / prediction / reference bindings, and aggregate count and delta arithmetic while recording source SHA-256 hashes. The two on006648 studies are development work on the same source and are not independent samples; the Cardillo study uses sentence-level published means. This adds no judgments and does not make the selected index a complete census.
