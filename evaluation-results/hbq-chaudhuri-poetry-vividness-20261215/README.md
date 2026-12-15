# Poetry imagery: matched reader comparison

On 25 short English poems, a direct vividness rating agreed with the ordering of existing readers' mean vividness ratings more often than the six-leaf CWR image-and-language score. The predeclared practical screen passed. This is a construct-specific development result, not proof that the full rubric is inferior or that a release candidate is validated.

Each method received the same extracted poem body and title. Predictions were frozen after the original run completed and all 50 native receipts were replayed; only then were reader values projected. All 25 planned poems have both model scores and eligible reader means. Of 300 possible pairs, one reader-mean tie is excluded. Tied model scores receive half credit.

| Method | Agree / oppose / tie | Credit on 299 strict pairs |
| --- | ---: | ---: |
| CWR image-and-language score | 61 / 88 / 150 | 0.4548 |
| Direct 1–7 vividness | 192 / 47 / 60 | 0.7425 |
| Word count | 210 / 84 / 5 | 0.7107 |
| Source DSI, higher assumed more vivid | 129 / 114 / 56 | 0.5251 |
| Source lexical diversity, higher assumed more vivid | 77 / 212 / 10 | 0.2742 |

Direct minus CWR is +0.2876 and direct minus length is +0.0318; the frozen screen required at least 20 poems and 100 strict pairs, direct minus CWR at least +0.05, and direct no worse than length. A 2,000-draw poem bootstrap for direct minus CWR gives a conditional 95% percentile range of +0.1434 to +0.4201. It resamples the observed poems and conditions on their observed reader means; pairs share poems and the same readers rated multiple poems. It is not a population or reader-sampling confidence guarantee. DSI and lexical-diversity values were exposed during source review and their direction as vividness measures was not validated; they are descriptive, post-exposure controls.

The CWR image score has four distinct values and reaches its exact and near ceiling on 17/25 poems; none reaches its floor. Direct has five distinct values and no exact or near endpoint scores. Outer 10% means at or within 10% of the range on each method's own scale. All CWR image scores report full assessment coverage, which is separate from discriminating power. These distributions and the many CWR ties show saturation in this panel; they do not establish why it occurs or that the direct judge is calibrated.

The source workbook has 96 participant keys and 25 poem keys, but two participant–poem keys are duplicated and two are missing. Both rows of each duplicated key were excluded; one poem has 92 valid singleton ratings and the other 24 have 96 each. No participant identifiers, individual ratings, poem texts or model responses are published. The authors' paper and source metadata, including titles, first lines and lexical statistics, were already seen; historical poem display and previous exposure are not fully established. Reader ratings are not expert judgments, and title-bearing, separate model evaluations do not reproduce the human procedure. The material's hosted-use rights and historical presentation were not independently established. This is neither an independent-confirmation cohort nor a general whole-work ranking.

The [source and preregistered protocol](../hbq-chaudhuri-poetry-source-v1/README.md) describe extraction and selection. [analysis-v1.json](analysis-v1.json) contains only aggregate results and input commitments. With the retained private prediction freeze, reference projection and lexical baseline alongside [analyze.py](analyze.py), run it with their exact hashes shown in the aggregate. A separately written [recount](independent_recount.py) independently reproduces each pair partition from those same private inputs. Neither reproducer contacts a provider. A successful local receipt replay establishes the recorded execution and output bindings, not independent provider-backend identity or remote settlement.
