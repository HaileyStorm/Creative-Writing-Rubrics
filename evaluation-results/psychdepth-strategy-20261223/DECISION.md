# Does dividing by the number of assessed answers help?

**No consistent benefit.** Pooling YES answers over assessed questions
instead of dividing by all twelve changed eight PsychDepth comparisons.
Seven ties became strict and one strict ranking became a tie. Neither
change helped on balance. In Dryad 26 ties became strict, two orders
became ties and ten reversed. Both Dryad outcomes improved slightly.
All paired ranges include losses. Keep applicability explicit for
diagnosis; these results do not justify treating a skipped question as NO.

| Target | Pooled credit | Fixed denominator | Difference [95% range] | Gain from breaking / adding ties / reversing |
|---|---:|---:|---:|---:|
| PsychDepth | .6083 | .6160 | −.0077 [−.0520, .0190] | −.0027 / −.0050 / .0000 |
| Dryad writing | .6345 | .6276 | +.0069 [−.0216, .0394] | +.0023 / .0000 / +.0046 |
| Dryad enjoyment | .6517 | .6379 | +.0138 [−.0167, .0501] | +.0092 / .0000 / +.0046 |

These [opened panels](APPLICABILITY.md) measure different things.
PsychDepth compares five readers' composites within ten premises,
giving each premise equal weight. All compared methods cover the same
51/61 stories, 110/158 pairs and 550/790 reader slots (29 reader ties).
Dryad covers 30/30 development stories, 362 rating events and 435 pairs
of pooled means (five writing and four enjoyment ties).
A tie by either side earns half. Dryad uses all pairs here, not the
[earlier rank correlation](README.md#can-one-changed-answer-erase-the-apparent-advantage).
No reference or model score was imputed. No new grading.

## Reader agreement and score compression

Each cell lists credit / tied pairs / scores near the floor / scores
near the ceiling. Near means within 10% of either endpoint, inclusive.
All exact endpoint counts are zero except those listed below. A dash
marks a method without a meaningful endpoint or without matched data.

| Method (scale) | PsychDepth (51) | Dryad writing (30) | Dryad enjoyment (30) |
|---|---:|---:|---:|
| Full CWR (0–100) | .546 / 0 / 0 / 0 | .613 / 0 / 0 / 1 | .632 / 0 / 0 / 1 |
| Pooled (0–1) | .608 / 12 / 4 / 0 | .6345 / 13 / 1 / 3 | .652 / 13 / 1 / 3 |
| Fixed (0–1) | .616 / 18 / 4 / 0 | .628 / 37 / 1 / 3 | .638 / 37 / 1 / 3 |
| Balanced facets (0–1) | .584 / 8 / 4 / 0 | .637 / 17 / 0 / 3 | .654 / 17 / 0 / 3 |
| Assessed count (0–12) | .567 / 52 / 0 / 46 | .538 / 142 / 0 / 24 | .539 / 142 / 0 / 24 |
| Words | .594 / 0 / — / — | .548 / 6 / — / — | .605 / 6 / — / — |
| Constant | .500 / 110 / — / — | .500 / 435 / — / — | .500 / 435 / — / — |
| Effect domain (0–1) | .624 / 16 / 1 / 0 | — | — |
| Adapted PDS (1–5) | .603 / 31 / 4 / 0 | — | — |
| Historical GPT-4 PDS (1–5) | .631 / 1 / 0 / 0 | — | — |
| Historical GPT-3.5 PDS (1–5) | .630 / 6 / 0 / 0 | — | — |

All twelve questions were assessed on 15 PsychDepth and 14 Dryad
stories. Balanced, fixed and pooled each reached the maximum on two
Dryad stories. Pooled minus full CWR was +.063 [−.027, .153] on
PsychDepth, +.022 [−.069, .109] on writing and +.020 [−.075, .111]
on enjoyment. Pooled did not reliably outperform the effect domain,
PDS or word count. The [historical PDS](../hbq-psychdepth-author-pds-20261214/README.md)
rows average three different personas per story. They match IDs and
metadata, not verified identical prompts, text bytes or budgets.

## Repeatability

Neither panel has matched repeat grades or a matched direct pairwise
judge in these inputs. On the **separate** [three-story P2 check](../hbq-p2-repeatability-pooled-20261115/README.md#do-the-focused-depth-scores-repeat)
full CWR, balanced and pooled each preserved 3/3 strict orders with no
ties, reversals or near-endpoint hits. Mean / maximum drift on 0–100
was .96 / 1.08, 2.78 / 8.33 and 3.03 / 9.09 respectively. No
repeatability estimate for these 81 stories follows. Persona changes,
deterministic reruns and reweighting are not independent readings.

## Replay

Run `python -B decision.py VISUAL_ROOT REPLAY_JSON RETAINED_ROOT`
using the [transport inputs](README.md#does-the-calibration-transfer-without-refitting)
and the retained author CSVs in `VISUAL_ROOT/psychdepth-author-pds-20261214`.
The [aggregate](decision.json) reports all credit and paired difference
intervals, scale counts and transitions. The 10,000 paired draws cross
premises and readers for PsychDepth and resample stories for Dryad.
Dryad draws condition on pooled ratings; shared evaluators and topic
clusters are not modeled. A separate ordered-pair recount using fractions
matched all 25 credits, tie counts and transition counts. No new human
references, fits, provider calls or promotion.
