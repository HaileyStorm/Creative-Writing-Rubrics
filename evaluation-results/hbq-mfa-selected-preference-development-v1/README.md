# Selected MFA preference comparison

The [subsequent membership check](../hbq-mfa-confirmation-plan-v1/README.md)
places all six selected targets in the original proposed confirmation set.
They must now be treated as development exposure across both releases.

This is a conditional development comparison of saved Sol/high HBQ-RS judgments with existing author-style expert and nonexpert preference ballots. Eight of 145 planned pairs were selected because both text banks had complete saved repeat-0 packets; they comprise 14 distinct banks and six targets. The selected sample is not representative or certified unused. The original individual score bytes were not independently authenticated: the scores were recomputed from saved records and matched the previously recorded aggregate, including the committed inventory of 308 terminal records. Historical helper identity remains a limitation. The ladder candidate and historical baseline returned identical scores in these banks.

| Panel | Correct / binary ballots | Ballot-weighted agreement | Equal-pair agreement |
|---|---:|---:|---:|
| Expert | 15 / 24 | 62.5% | 62.5% |
| Nonexpert | 81 / 160 | 50.625% | 50.78% |

All 184 planned ballots had binary preferences, and all CWR comparisons were determinate. The panels' majorities agreed on four pairs and disagreed on four; on three of the agreements both favored CWR's choice, and on one both favored the other. There were no tied panel majorities. Ballots, pairs, targets, and raters need not be independent; no population, reliability, superiority, statistical significance, or confirmation claim follows. This does not compare a matched holistic judge or establish a candidate improvement. No new model contact, vote, or promotion occurred.

## Reproduction and scope

The JSON files contain aggregate results only. `reproduce.py` and `reproduce-panel.py` require the separately retained private prediction freeze, frozen selection and extractor, and original author-style source blobs. They verify the expected SHA-256 commitments, and the source blobs' byte counts and Git blob hashes. They read the source blobs in full into memory but decode only the selected preference and identity fields; they do not export individual ballots, text, or rationales. The private inputs are not distributed here, so this is not a self-contained public reproduction. The scripts replay the local comparison, not the original model run or its native receipts.

Run with Python 3.10+ and paths to the authorized local inputs, using fresh output paths:

```text
python reproduce.py --predictions PREDICTIONS --frozen-root FROZEN --source-root AUTHOR_STYLE --output BALLOTS.json
python reproduce-panel.py --predictions PREDICTIONS --frozen-root FROZEN --source-root AUTHOR_STYLE --aggregate BALLOTS.json --output PANELS.json
```

Both commands were checked against the retained local inputs; outputs matched the two committed aggregate files byte-for-byte. The predictions freeze predates the local preference projection. All source and participant-level material remains private. This dataset's prior exposure and its native backend identity are not established by these comparisons.
