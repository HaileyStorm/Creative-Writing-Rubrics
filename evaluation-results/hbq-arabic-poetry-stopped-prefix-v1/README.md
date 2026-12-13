# Arabic poetry: stopped development pilot

The planned study paired CWR with an adapted whole-poem aesthetic-appeal comparator on 25 Arabic poems from five prompt groups, using existing ratings from two source-labeled readers. The serial run completed ten cases from two groups; the next case timed out during its CWR arm and remains held without resend. Fifteen cases, including three full groups, remain incomplete. A successful result on the prefix does not resolve the held request or justify filling in the missing cases.

The source is the [Arabic poetry research repository](https://github.com/Kareem-3del/arabic-poet/tree/18a6479654a8cf86b52de29b92c85c00ca62b5a3). The original paper used for the comparator's 1–7 aesthetic-appeal question is [this separate poetry-rating study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12675506/); the model comparator does not reproduce its human procedure. The pilot reconstructed the source repository's published reader layout and instructions. The historical workbooks actually seen by these readers, their identities and independence, and the precise full provider context are not independently authenticated. These were selected, previously exposed development materials, not unused confirmation data.

## Score distributions on the ten completed cases

| Method | Scale | Observed range | Distinct values | Exact floor / ceiling | Near floor / ceiling | Tied case pairs |
| --- | --- | --- | ---: | --- | --- | ---: |
| CWR | 0–100 | 8.680–85.502 | 10 | 0 / 0 | 2 / 0 | 0 |
| Direct aesthetic-appeal comparator | 1–7 | 1–6 | 4 | 2 / 0 | 2 / 0 | 10 |

Near-floor and near-ceiling mean ≤10 and ≥90 after affine mapping to 0–100. CWR returned SCORED and VALID gates for all ten cases; saved weighted coverage ranged 0.990–1.000 and the mean width of saved score bounds was 0.914 points. Those bounds describe unassessed rubric criteria, not sampling intervals or guaranteed completion envelopes. The two methods have different scales and constructs; the discrete comparator naturally admits more ties.

## Comparison with existing readers

For each reader and each of the source's `overall` and `quality` axes, compare cases within the same prompt group, on cases where both methods and that reader have values. Exclude reader ties; award a method one point for the same direction, zero for the opposite direction and half for a method tie. The table first averages within each covered prompt, then weights the two covered prompts equally.

| Reader / axis | Strict-reference pairs | Reader ties | CWR credit | Comparator credit |
| --- | ---: | ---: | ---: | ---: |
| A / overall | 19 | 1 | 0.950 | 0.894 |
| A / quality | 16 | 4 | 1.000 | 0.938 |
| B / overall | 18 | 2 | 0.944 | 0.861 |
| B / quality | 15 | 5 | 0.944 | 0.889 |

Each comparison has 50 planned within-prompt pairs; 30 are missing because cases did not complete. The equal-prompt averages cover only two of the five planned groups, and neither cases nor pairs are independent. The prefix is ordered and nonrandom: each covered prompt contains the same five source systems, and CWR ran before the comparator. These small descriptive results do not establish model superiority, human validity, a population performance estimate, a causal effect or candidate promotion.

## Reproduction and boundaries

`summarize_stopped_prefix_v1.py --root <private-pilot-root> --output <new-output.json>` checks the pinned plan, held record, prior aggregate and saved per-case score, verdict and comparator response hashes, then emits only aggregate fields. It decodes the saved score/admission records and original comparator response in memory; it does not publish individual poems, rationales or ratings. The completed-case records and the previous V6 aggregate remain private inputs. Their hashes bind saved bytes but do not independently prove provider execution, exact physical transmission, actual reader presentation or settlement. The previous analyzer produced the reader-comparison aggregates from the saved source ratings; the summary does not independently rerun those comparisons.

Plan SHA-256 `093a9d99febbdf334b7c6c9e06866458dd2d195eb7006a3483cd54cb17a3f9c1`; held record `6e7231b371d64b627fc05bbd0339f24a7567f122c24d4b6d7ffee92501446bf3`; previous aggregate `54ad8f69899620ea51621a70a2bffb873177a6c1779ad718690912b128c20d8c`; new aggregate `a920b419558b48c0854bf103453a30b7a84eb5864b54b6e806a98d5e1a0a5f97`. No new judgments, provider calls, manual human labels or old-request retries were made for this report.
