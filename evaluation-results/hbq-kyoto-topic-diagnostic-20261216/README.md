# Kyoto reader comparison within topics

On the same 12 previously examined stories, the whitespace-length control aligned with the reader ordering on **14 of 18 within-topic pairs**, while CWR aligned on **10 of 18**. This descriptive gap remains after restricting comparisons to the same topic; differing topic mix alone does not account for it. It does not show that adding length to CWR would improve judgments or that length causes reader preference.

There are three topics with four stories each. Each topic supplies six pairs. Both reader outcomes had a strict ordering on all 18 within-topic pairs. The table gives agreement credit, with a method tie receiving half a point.

| Method | Enjoyment: agree / tie / oppose | Credit | Pleasing style: agree / tie / oppose | Credit |
|---|---:|---:|---:|---:|
| CWR | 10 / 0 / 8 | 0.556 | 10 / 0 / 8 | 0.556 |
| TTCW14 | 10 / 1 / 7 | 0.583 | 11 / 1 / 6 | 0.639 |
| Whitespace token count | 14 / 0 / 4 | 0.778 | 14 / 0 / 4 | 0.778 |
| 20 published model conditions | see [aggregate](result.json) | 0.500–0.694 | see aggregate | 0.583–0.694 |

For each outcome, the length control was correct and CWR wrong on seven pairs; CWR was correct and length wrong on three, both were correct on seven and both wrong on one. Those marginal counts are equal across outcomes, but the two reader axes ordered 16 of the 18 pairs in the same direction and two in opposite directions; they are not independent replications. The JSON also provides all 48 cross-topic pairs and all 66 combined pairs, reporting reader ties and method ties separately. Across-topic strict-reference denominators are 47 for enjoyment and 46 for style.

CWR and TTCW scores come from the original saved 12-story profiles, and their full-panel correlations reproduce the earlier [reader-reference aggregate](../hbq-reader-reference-descriptive-v1/README.md). The length control counts whitespace-delimited tokens in the released survey-side strings. It is a distinct tokenizer from the lexical-token measure in that earlier report; full-panel rho here is 0.849 for enjoyment and 0.647 for style. The authors' published model outputs and reader data were linked using the existing source-row mapping. The [20-condition comparison](../hbq-kyoto-author-reader-20261216/README.md) describes the different source conditions: 11 of 12 released model and survey story strings differ, and context was not matched. The original CWR condition also withheld topic and tone shown to readers. Thus none of these numbers is a clean comparison of methods on identical displayed inputs.

This is an exploratory analysis on 12 selected, already exposed stories, 115 reader records and three topics. Pairs share stories and readers; reader identity, historical exclusions and actual rendering are not independently established. The larger model table does not add reader observations, and model execution is not independently authenticated. No population uncertainty, causal length effect, calibration, candidate improvement or promotion follows. The previous full-panel rho results and this conditional pair-credit measure have different denominators and answer different questions.

`analyze.py HUMAN_CSV MODEL_CSV PRIVATE_MAPPING_JSON PRIVATE_PROFILES_JSON LENGTH_BASELINE_JSON` checks each input SHA-256 and emits only aggregate counts. The human and model tables are from the [authors' pinned source](https://github.com/ku-nlp/creativity-evaluation-artifact/tree/120c47958bd4941e8d6abd6995dc858b53515788/study1_human/data); the mapping, scored profiles and survey-side token counts are retained locally. A separate cross-product recount reproduced the CWR/length within-topic partitions on both reader axes; it does not independently verify native execution or reader provenance. No new judgment, provider call or individual rating is published.
