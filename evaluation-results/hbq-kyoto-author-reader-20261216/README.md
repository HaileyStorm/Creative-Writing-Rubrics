# Kyoto reader comparison: 20 historical model conditions

On these 12 previously studied stories, all 20 published model conditions had higher descriptive rank correlations with both reader enjoyment and pleasing style than the earlier CWR result. This is a **qualified source-condition comparison**, not a controlled leaderboard: the published model and CWR conditions did not have the same prompts or reliably identical story bytes. The result is unfavorable to CWR on this selected panel, but does not establish which method would win on matched inputs or generalize beyond it.

The reader outcomes are separate 1–7 ratings of **enjoyment** and **pleasing style**, averaged within each story. The source has 115 rows, 9 or 10 per story, across three topics; distinct reader identities are not established. All 20 model conditions have one published table value per story, for both corresponding fields. The CWR and TTCW estimates are copied from the earlier [reader-reference report](../hbq-reader-reference-descriptive-v1/README.md), whose 12-by-two retained reader means were checked against the exact source CSV and original membership mapping. No new judgments or provider calls were made.

| Condition | Enjoy rho | Style rho | Enjoy Δ vs CWR | Style Δ vs CWR | Floor 1 E/S | Ceiling 7 E/S | Ties E/S (of 66) |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-4.1 | +0.475 | +0.448 | +0.482 | +0.521 | 0/0 | 0/9 | 39/39 |
| GPT-5.4 (high reasoning) | +0.384 | +0.277 | +0.391 | +0.351 | 0/0 | 0/5 | 29/17 |
| GPT-5.4 (medium reasoning) | +0.530 | +0.226 | +0.537 | +0.300 | 0/0 | 0/5 | 37/19 |
| GPT-5.4 (no reasoning) | +0.446 | +0.239 | +0.453 | +0.313 | 0/0 | 0/4 | 31/19 |
| Gemini 2.5 Pro | +0.505 | +0.228 | +0.512 | +0.301 | 0/0 | 7/10 | 25/46 |
| Gemini 2.5 Pro (budget=128) | +0.446 | +0.448 | +0.453 | +0.521 | 0/0 | 8/9 | 31/39 |
| Gemini 2.5 Pro (budget=32768) | +0.260 | +0.379 | +0.267 | +0.452 | 0/0 | 8/9 | 30/37 |
| Gemini 3 Pro Preview | +0.524 | +0.256 | +0.531 | +0.330 | 0/0 | 0/4 | 36/17 |
| Gemini 3 Pro Preview (budget=128) | +0.370 | +0.236 | +0.377 | +0.310 | 0/0 | 1/4 | 29/17 |
| Gemini 3.1 Pro (high) | +0.524 | +0.151 | +0.531 | +0.225 | 0/0 | 0/3 | 36/19 |
| Gemini 3.1 Pro (low) | +0.664 | +0.366 | +0.671 | +0.440 | 0/0 | 0/1 | 29/29 |
| Gemini 3.1 Pro (medium) | +0.288 | +0.151 | +0.295 | +0.225 | 0/0 | 0/3 | 27/19 |
| Llama 3.1 70B | +0.293 | +0.379 | +0.300 | +0.452 | 0/0 | 2/9 | 17/37 |
| Llama 3.1 8B | +0.261 | +0.382 | +0.268 | +0.456 | 0/0 | 0/9 | 29/36 |
| Phi-4 (standard) | +0.069 | +0.120 | +0.076 | +0.194 | 0/0 | 0/3 | 22/21 |
| Qwen 3 32B (thinking_off) | +0.436 | +0.245 | +0.443 | +0.318 | 0/0 | 6/8 | 18/31 |
| Qwen 3 32B (thinking_on) | +0.583 | +0.483 | +0.590 | +0.556 | 0/0 | 8/9 | 28/37 |
| Qwen 3 8B (thinking_off) | +0.206 | +0.197 | +0.213 | +0.271 | 0/0 | 2/10 | 22/45 |
| Qwen 3 8B (thinking_on) | +0.274 | +0.433 | +0.281 | +0.507 | 0/0 | 3/9 | 21/36 |
| o4-mini (reasoning) | +0.317 | +0.246 | +0.324 | +0.320 | 0/0 | 0/4 | 22/13 |

All model rows are 12/12; no model row is missing. The Δ columns subtract CWR's fixed-12 rho on the same axis. Ties count tied model-score pairs across the 66 story pairs; E/S denotes enjoyment/style. Floor and ceiling are **exact endpoints** of each 1–7 model scale, not near-floor/near-ceiling thresholds. For comparison, CWR's fixed-12 rhos were −0.007 / −0.074, with 0/12 at the exact 0 or 100 endpoints and 0/66 tied pairs. TTCW14 was +0.223 / +0.188, with 0/12 at either endpoint and 6/66 tied pairs. Lexical token count was +0.821 / +0.627; raw type/token ratio was +0.046 / 0.000. These controls do not establish causal effects of length. Holistic, compact and Oregon each had only 11 of 12 numeric scores, so their fixed-12 correlations are unavailable; their smaller-sample diagnostics are in the earlier report.

The JSON includes per-condition score means, distinct values, exact endpoint counts, ties, and concordant/discordant/model-tied pairs both across all 66 pairs and within topic (18 pairs before excluding reader ties). Pair credit gives model ties half credit and excludes reader ties. Cases and comparisons reuse stories, topics and model families; they are not independent samples. No uncertainty interval, multiplicity adjustment, expert-alignment claim, human ceiling or causal conclusion is established. The candidate and baseline remain unpromoted.

**Input comparability:** the source audit found only one of the 12 released generation-side story strings exactly matched the corresponding survey-side story string. The original CWR condition also withheld topic and tone that the survey displayed, while the authors' model condition presented them; actual runtime/rendered bytes are not independently established. The author-table enjoyment and stylistic-quality scores are treated as published outputs, not independently authenticated native model calls. In particular, the historical detailed raw-record admission had checked the creativity field, not these two fields. Published model conditions are not repeat judgments or independent readers. The small, selected, exposed set and topic clustering preclude prospective or population claims.

Sources: Sathya, Huang and Cheng, [A Framework for Evaluating AI-Generated Creativity](https://aclanthology.org/2026.aacl-long.203/); authors' [pinned model table](https://github.com/ku-nlp/creativity-evaluation-artifact/blob/120c47958bd4941e8d6abd6995dc858b53515788/study1_human/data/llm_ratings.csv), [pinned reader table](https://github.com/ku-nlp/creativity-evaluation-artifact/blob/120c47958bd4941e8d6abd6995dc858b53515788/study1_human/data/human_ratings.csv), and [data license](https://github.com/ku-nlp/creativity-evaluation-artifact/blob/120c47958bd4941e8d6abd6995dc858b53515788/DATA_LICENSE.md) (CC BY 4.0). Source data and individual outcomes are not redistributed here.

Reproduce the model-side aggregate with the exact public CSVs:

```text
python -B analyze.py human_ratings.csv llm_ratings.csv > result.json
```

The script checks the respective SHA-256 digests `ad8531a089403b5b0a9b2fae067bd1afcfb5a4544f94a2688a6460e37f9a53e8` and `0c6deb17a57ed5d04f7a0c42388ada259924e85ba0112829571df16f84f06f37` and the 115-row, 12-story and 20-condition geometry. Its optional third argument is the private retained target-mapping directory; with it, the script also checks the 24 previously used story means without publishing the mapping or values. The 40 rank correlations were independently reproduced using exact-fraction midranks and a separate squared-rank-difference calculation. This is a retrospective development comparison, not a new prospective confirmation.
