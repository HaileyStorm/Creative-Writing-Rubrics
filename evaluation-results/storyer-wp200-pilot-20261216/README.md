# StoryER WP200: small matched development comparison

This is a selected, partially exposed development comparison, not independent confirmation. Eleven of twelve planned stories have completed CWR and direct judgments. The twelfth case stopped and remains held. We compare the same eleven stories against the ordering in the authors' released WP200 correlation file; no stories or individual reference values are published here.

| Method | Pair credit, 47 strict reference pairs | Predicted ties | Spearman, 11 stories |
| --- | ---: | ---: | ---: |
| Full CWR score | 29/47 = 0.617 | 0 | 0.340 |
| Direct quality rating | 35/47 = 0.745 | 10 | 0.604 |
| Word count | 32/47 = 0.681 | 0 | 0.423 |
| Fixed-verdict CWR without mechanics | 31/47 = 0.660 | 0 | 0.395 |

Pair credit awards one point for agreement with the reference order and half a point for a prediction tie; reference ties are excluded. The common eleven stories produce 55 possible pairs, eight of which tie on the released reference. Pairs share stories and are not independent observations. The direct rating exceeds CWR by 6/47 = 0.128, and word count exceeds CWR by 3/47 = 0.064, on this same subset. This small, nonrandom sample does not establish a population ranking.

The mechanics-omission projection changed two pair directions and improved credit by 2/47 = 0.043 over baseline, below the preselected 0.05 improvement threshold; it also fell below direct and word count. Its preselected screen therefore failed. A second frozen ladder projection gave the same ranking and pair credit as baseline in these cases. Both are fixed-verdict development projections, not new model judgments or a production rubric change.

## Matched score distributions

Among the same eleven stories, CWR produced eleven distinct values and no ties among all 55 story pairs. None was at or within 5% of either endpoint of its 0–100 scale. The direct 1–5 rating used four values: two scores of 1, three of 2, four of 3 and two of 4. Thus two of eleven were at the floor, none at the ceiling, and eleven of 55 pairs tied; ten of those ties occur among the 47 strict-reference pairs in the table above. With a discrete 1–5 scale the inclusive 5%-of-range endpoint count equals the exact endpoint count. Word count has no fixed scale endpoints. This selected development sample does not establish population saturation or calibrated quality.

[Aggregate](score-distribution.json) · [Reproducer](score_distribution.py). Run `python score_distribution.py <private-prediction-freeze.json>` using the retained, hash-pinned freeze; output contains aggregate counts only.

## Where predictions disagree

This post-hoc diagnostic partitions the same 47 strict-reference pairs. When CWR and direct made opposite strict choices, direct agreed with the released reference in all **5/5** and CWR in **0/5**. Direct tied on 10 further pairs where CWR made a strict choice: CWR agreed on four and opposed six. Therefore a hypothetical direct-first, CWR-on-ties rule would receive **34/47**, versus direct alone **35/47**, on this sample. It was selected after these outcomes were opened and is not a proposed production rule.

CWR and word count made opposite strict choices on **19** pairs; CWR agreed on eight and word count on eleven. Direct and word count made opposite strict choices on nine pairs, agreeing on five and four respectively. Direct also tied ten times when word count was strict; word count agreed on three of those ten. Disagreement subsets are conditioned on the methods and share stories, so these small counts do not establish a general advantage, explain its cause or constitute independent confirmation.

[Aggregate](disagreement-v2.json) · [Reproducer](disagreement.py). Run `python disagreement.py --study-dir <private-study-dir> --source-dir <pinned-source-dir> --output <new-output.json>` with the same retained inputs described below.

## Story-level sensitivity

A 10,000-draw paired bootstrap resampling the eleven matched stories gives a CWR-minus-direct pair-credit difference of −0.128 with conditional 95% percentile range [−0.371, +0.056], and CWR-minus-words −0.064 [−0.389, +0.242]. The analysis preserves the paired predictions within each sampled story, omits tied reference pairs and independently reproduces the observed 29/47, 35/47 and 32/47 counts. These ranges condition on the selected sample, the released reference values and fixed model judgments; they do not account for reader sampling, the missing case or uncertainty in source presentation, and are not population confidence guarantees.

The [aggregate](bootstrap-v1.json) and [reproducer](bootstrap.py), including the [restricted source reader](extract_reference_v2.py), use seed 20261216. Run `python bootstrap.py --study-dir <private-study-dir> --source-dir <pinned-source-dir> --output <new-output.json>`. The private directory must contain the hash-pinned frozen predictions and prior aggregate analysis; the source directory must contain `story_correlation.pinned.pkl`. They are not published here. The reader checks the complete source hash and blocks pickle object-construction opcodes; the output contains aggregate differences only.

## Reference and limitations

The [StoryER paper](https://aclanthology.org/2022.emnlp-main.114.pdf) describes human ratings on a 1–5 scale. The pinned authors' released correlation file instead contains finite values in [0,1]; the authors' [evaluation code](https://github.com/sairin1202/StoryER/blob/0f59b7f04d4b37b05bdd8ff68d6728d6d97c35a3/train.py#L795) uses those stored values directly for Spearman correlation. The transformation from the described human ratings to these stored values has not been established. We therefore report only ordering-based metrics, not absolute scores, scale calibration or inferred raw reader means.

The original reader expected 1–5 values, decoded the source in memory and stopped on the mismatch. A separately versioned correction accepting the observed 0–1 source scale was made **after** that exposure. The original predictions and both scoring alternatives had already been frozen; no source value, prediction, missing case, pairwise rule or verdict was changed. The corrected and original analyzers gave identical rank, tie and missingness results on a synthetic monotone-transform witness; this demonstrates the analysis property, not the historical source transformation. The complete 200-row source was decoded in memory. The 12 selected examples include five exact and seven whitespace-normalized prompt links; the original reader presentation and full context are not established. There was prior source exposure, and the source links, reader identity and model backend have not been independently authenticated. The case-32 failure remains missing, with no resend or substitution. The original nine-case worker joined successfully and all eleven completed saved receipt/score paths were locally replayed; that is not proof of remote settlement or backend identity.

Pinned source SHA-256: `e11fa4ad262c0f2feb27e8458bd65e701afde2b11d4322dddafac892ad5490fa`. Frozen predictions: `f4a9cfe0d6dbc754cbf91b3966be444bc995381bc985da6d6850756f318a8941`. Local replay: `4b6516f3ace1a2e2b9c408e4b9a7336a833c975d6523cc4d1612abccbc68789d`. Aggregate analysis: `8034f5abd7c6ea8ddba41dd5c7e3a92e6e91efdae36402aca0617dea792a3ae0`. Mechanics and ladder aggregate hashes are `6665832ef7287aca87546e77416fd9fe6f0d33b9abdd35f693170cef7642bfc5` and `dacb3c633d3926d6564583ed3709c9173748765d4127a4eaff0b27946cd8b5ae`. These hashes identify retained local research artifacts; they do not make private inputs public or establish independent replication.
