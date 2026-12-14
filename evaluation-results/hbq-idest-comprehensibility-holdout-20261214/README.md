# IDEST comprehensibility: multilingual holdout

Confidence weighting raised agreement with reader rankings from **0.5664 to 0.6725** on a reserved IDEST sample. It also scored above a direct comprehensibility rating (0.6176) and inverse word count (0.5908). The projection tied fewer pairs, but its performance varied by language. In Spanish, it scored 0.4769, below the canonical 0.5000 and the inverse word count control's 0.8846.

The plan reserved 12 translated micro-stories in each of six original language groups. It excluded 60 earlier selections and known or plausibly related source examples. Predictions were frozen before opening the selected English-reader mean comprehensibility ratings. Grading used GPT-6.1 Sol at high effort. The projection kept the canonical judgments and weights, used the judge's confidence for YES and one minus confidence for NO, and excluded unassessed criteria. Direct used a separate 1–9 rating; inverse word count ranks shorter stories higher.

Of 72 planned stories, **70** had all predictions and a reader mean. The other two cases remained held and were excluded without replacement. Of 396 planned pairs, 22 lacked predictions and six had equal reader means, leaving **368 strict pairs** shared by all methods. Correct ordering earned 1, a predicted tie 0.5, and reverse ordering 0. The headline score averages the six language credits equally. Counts below are pooled across languages, so their pooled credit can differ from the headline.

| Method | Equal-language credit | Matches | Ties | Reversals | Near floor / near ceiling |
| --- | ---: | ---: | ---: | ---: | ---: |
| Canonical seven-criterion score | 0.5664 | 55 | 307 | 6 | 0 / 64 |
| Confidence projection | 0.6725 | 230 | 36 | 102 | 0 / 64 |
| Direct comprehensibility rating | 0.6176 | 122 | 212 | 34 | 0 / 37 |
| Inverse word count | 0.5908 | 215 | 6 | 147 | — |

The endpoint counts use the bottom and top 10% of each bounded scale, inclusive, for the same 70 cases. The projection tied just 36 of 368 pairs versus 307 for the canonical score, even though both placed 64 of 70 stories near the ceiling. Fewer ties also meant more reversals.

The projection gained **10.61 percentage points** over canonical and **5.49 points** over direct. The pre-set practical screen required at least ten common cases per language, a gain of at least five points over canonical, and a deficit of no more than three points against direct. This sample met all three conditions. A 2,000-draw paired bootstrap resampled stories within each language; its central 95% ranges were +2.06 to +18.49 points versus canonical and −2.20 to +12.81 versus direct. These are descriptive ranges for this selected sample. Pairs share stories and may share readers; the bootstrap does not establish a population effect or a reliable advantage over direct.

All 70 completed cases were replayed from saved receipts. The original 49-case prefix lacks a process join; the 21-case continuation has a recorded completion. This is a **within-source holdout** for comprehensibility. Prior reader overlap, model exposure, and exact reader presentation remain uncertain. It does not establish cross-dataset validation, calibrated confidence, or improvement in whole-work literary quality.

Run `python -B reproduce.py` beside [aggregate.json](aggregate.json) to recompute language-weighted credits, pooled counts, and the practical screen from the published counts. With authorized access to the retained source aggregate, `python -B reproduce.py --project PATH` regenerates the public JSON after checking the source hash. The bootstrap and occupancy summaries come from the retained case-level analysis; this package cannot reproduce them from public counts. It contains no story text, individual ratings, or individual model results.

Source: [IDEST dataset article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9544016/).
