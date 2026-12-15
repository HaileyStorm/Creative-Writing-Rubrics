# PsychDepth: comparison with the other readers

On this exposed development panel, the mean ratings of four other readers agree with the held-out reader more often than either saved model measure on the five-dimension composite. This is a useful reference point, not a human-performance ceiling: the peer measure uses four ratings, while the model measures use their own different prompts and conditions.

The panel is the same [51 of 61 planned stories](../hbq-psychdepth-author-pds-20261214/), ten premises and five recurring undergraduate readers: 110 of 158 planned within-premise pairs, or 550 of 790 planned reader–pair slots per dimension. For each pair and reader, the peer prediction compares the mean scores of the **other four** readers; the evaluated reader is excluded. For the composite, each reader's five dimension scores are averaged before the pair comparison. A match earns one point, an opposite ordering zero, and a tie from either the prediction or held-out reader one half. Credits use all 550 available slots, including reader ties, and average within premise before weighting the ten premises equally. The strict-slot counts are provided for context. These are derived from scalar ratings, not direct pairwise votes.

| Reader target | Strict reader slots / 550 | CWR overall | Adapted PDS | Other four readers' mean |
| --- | ---: | ---: | ---: | ---: |
| Five-dimension composite | 521 | 0.5457 | 0.6030 | 0.6540 |
| Authenticity | 411 | 0.5310 | 0.5237 | 0.5390 |
| Empathy | 422 | 0.5303 | 0.5697 | 0.6050 |
| Engagement | 449 | 0.5287 | 0.5067 | 0.6377 |
| Emotion provoked | 427 | 0.5113 | 0.5237 | 0.5640 |
| Narrative complexity | 429 | 0.5133 | 0.5777 | 0.5903 |

For the composite, the CWR-minus-peer difference is −0.1083 and PDS-minus-peer is −0.0510. Omitting one premise at a time gives ranges of −0.1315 to −0.0759 and −0.0737 to +0.0137 respectively. These are descriptive sensitivity ranges, **not confidence intervals**. The [aggregate](aggregate.json) also reports results pooled over strict reader slots, including each method's ties.

The same five readers and stories recur across comparisons, and the peer averages share four of those readers; the 550 slots are not independent observations. Source selection, ten premises, missing stories, different model prompts and model-versus-human information, and unresolved historical text presentation and encoding all limit the comparison. Dimensions and analysis were selected after the data were examined. This does not establish an upper bound, population reliability, independent confirmation, causation or a release decision. It does not add any human judgments or model requests.

To reproduce using retained private inputs, run `python -B analyze.py --visual-root <retained-visualization-root> --output <new-output.json>`. The script checks pinned sources, reconciles CWR and PDS against the previous equal-premise results, and decodes only the already-exposed 51 selected stories' reader rows after byte-level filtering. A separately written peer calculation reproduced all six equal-premise credits and strict-slot results. Neither individual text nor ratings are published here.
