# Nonlinear stories: retained automated-comparator summary

This provider-free development analysis reuses public model outputs from [Can LLMs Tell Stories Out of Order?](https://arxiv.org/abs/2610.21468) and its [source repository at commit `91aebc5`](https://github.com/Starscream-11813/LLM-nonlinear-storytelling/tree/91aebc5b057e02aa5b32403eb58b4c742ab11fbb). It compares Gemini 3.1 Pro's published pairwise and single-model five-item psychological-depth judgments for two GPT-5.6 Sol stories generated from the same events, with and without an ordering cue. A codepoint-length direction is included as a simple baseline.

The source has 14 planned story pairs. Two uncued outputs are the same short refusal even though their records report `ok`; they are unavailable for a matched story comparison. Of the other 12, the saved pairwise judge consistently chooses the free story on seven and the cued story on two; its two presentation orders disagree on three. The saved five-item depth totals favor free on seven and cued on five. Of the nine pairs with a consistent pairwise direction, four agree with the depth direction and five differ. The longer text is free on nine and cued on three. Counts refer to the same 12 pairs, not independent samples.

The original author's [judge code](https://github.com/Starscream-11813/LLM-nonlinear-storytelling/blob/91aebc5b057e02aa5b32403eb58b4c742ab11fbb/experiments/judge.py) calls order disagreements ties; this report keeps them separate. The code matches source generations and judgments by story ID and generator, but the saved judgment rows do not independently authenticate the exact bytes sent to the original judge. Original generation instructions differ across conditions. The short-output screen is not an assurance that every remaining text is complete or suitable. Codepoint length is not a causal or quality measure.

These are selected, exposed development results from existing automated judgments. They do not measure agreement with human preferences, establish model superiority, validate a rubric, or provide independent confirmation. No human response file or new model call is used here. The future CWR study retains the full 14-pair denominator and treats the two source refusals as unavailable.

## Reproduce

The script requires Python 3.10 or newer and four original JSONL files from the exact commit. It validates each file's SHA-256 and outputs aggregate JSON; it does not print, modify, or redistribute the stories. Obtain the four files from these source paths:

* [`GPT-5.6_Sol__T5_prose_cued.jsonl`](https://github.com/Starscream-11813/LLM-nonlinear-storytelling/blob/91aebc5b057e02aa5b32403eb58b4c742ab11fbb/experiments/raw/GPT-5.6_Sol__T5_prose_cued.jsonl)
* [`GPT-5.6_Sol__T5b_prose_free.jsonl`](https://github.com/Starscream-11813/LLM-nonlinear-storytelling/blob/91aebc5b057e02aa5b32403eb58b4c742ab11fbb/experiments/raw/GPT-5.6_Sol__T5b_prose_free.jsonl)
* [`judge_Gemini_3.1_Pro__pairwise.jsonl`](https://github.com/Starscream-11813/LLM-nonlinear-storytelling/blob/91aebc5b057e02aa5b32403eb58b4c742ab11fbb/experiments/raw/judge_Gemini_3.1_Pro__pairwise.jsonl)
* [`judge_Gemini_3.1_Pro__pds.jsonl`](https://github.com/Starscream-11813/LLM-nonlinear-storytelling/blob/91aebc5b057e02aa5b32403eb58b4c742ab11fbb/experiments/raw/judge_Gemini_3.1_Pro__pds.jsonl)

```sh
python reproduce.py --cued GPT-5.6_Sol__T5_prose_cued.jsonl \
  --free GPT-5.6_Sol__T5b_prose_free.jsonl \
  --pairwise judge_Gemini_3.1_Pro__pairwise.jsonl \
  --pds judge_Gemini_3.1_Pro__pds.jsonl
```

Only the reproduction code and aggregate description are supplied here. The source repository states an MIT license; underlying event annotations derive from published works, so the repository license alone does not settle every underlying right.
