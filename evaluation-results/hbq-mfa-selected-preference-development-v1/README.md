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

## Did CWR beat simple text baselines?

**The answer differed by panel.** On the same eight pairs, CWR matched
15 of 24 expert ballots against 10 for either lexical rule. Nonexperts
favored the longer excerpt on 108 of 160 ballots, compared with 81
matching CWR. Removing one target at a time could erase either panel's
gap between CWR and length. These are development results, not evidence
that longer writing is better.

| Panel | Method | Ballots matched | Equal-pair credit | Majorities matched / 8 | Minus CWR [omit one target] |
|---|---|---:|---:|---:|---:|
| Expert | CWR | 15/24 | .625 | 6 | — |
| | Longer | 10/24 | .417 | 3 | −.208 [−.238, .000] |
| | Higher type-token ratio | 10/24 | .417 | 3 | −.208 [−.286, −.095] |
| Nonexpert | CWR | 81/160 | .508 | 4 | — |
| | Longer | 108/160 | .664 | 5 | +.156 [.000, .179] |
| | Higher type-token ratio | 72/160 | .456 | 5 | −.052 [−.265, .056] |

All 14 CWR scores differed. One reached 100, seven were at least 90
and none was at or below 10. No method tied on any pair. The lexical
controls are deterministic and have no fixed word-count ceiling.
Only the first CWR reading is available here; the ladder reuses those
answers and does not measure repeatability.

Count Unicode word runs (`\w+`) after case folding. Divide the number
of distinct tokens by the count for type-token ratio. Average ballot
agreement within each pair, then average the eight pairs equally. A
majority counts once regardless of its margin. Omission ranges remove
all pairs for each of six target authors in turn; they are not confidence
intervals. An independent recount compared the two source excerpts in
each ballot's original order and matched all six rows.

Run [baselines.py](baselines.py) with the same arguments as
`reproduce.py` below, using a fresh `--output` for the original ballot
aggregate. Standard output contains the [lexical and peer comparisons](baselines.json).
It resolves text only for the previously selected ballots and checks
the original result before computing the controls.

## How often did voters agree with each other?

For each ballot, compare the choice with one uniformly selected **other**
voter on the same pair (averaged over all possible peers), then with the
majority of all remaining voters. A split earns half credit. Each pair
has equal weight. The final column deliberately includes the focal vote
to show how much that inflates agreement.

| Panel | Voter IDs | Ballots | CWR | One peer | Remaining majority | Including self |
|---|---:|---:|---:|---:|---:|---:|
| Expert | 13 | 24 | .625 | .583 | .583 | .792 |
| Nonexpert | 135 | 160 | .508 | .638 | .625 | .723 |

No ID voted twice on a pair. With three experts per pair, a split
between the other two gives exactly the same expected credit as one
random peer. Three pairs were unanimous; the other experts tied on
10/24 held-out ballots. Nonexperts had 19 or 21 votes per pair, no
unanimous pairs and 30/160 held-out ties. The one-peer column keeps
the comparison group the same size across panels. A separate ballot
recount reproduced both weighting schemes and tie counts.

Dropping one target author at a time reversed the sign of the one-peer
minus CWR gap on both panels (expert −.190 to +.067; nonexpert −.054
to +.168). These are sensitivity ranges. The eight selected pairs
cannot establish that CWR beats experts. Agreement across voters
measures neither repeatability within a voter nor a ceiling on CWR.

## Reproduction and scope

The JSON files contain aggregate results only. `reproduce.py` and `reproduce-panel.py` require the separately retained private prediction freeze, frozen selection and extractor, and original author-style source blobs. They verify the expected SHA-256 commitments, and the source blobs' byte counts and Git blob hashes. They read the source blobs in full into memory but decode only the selected preference and identity fields; they do not export individual ballots, text, or rationales. The private inputs are not distributed here, so this is not a self-contained public reproduction. The scripts replay the local comparison, not the original model run or its native receipts.

Run with Python 3.10+ and paths to the authorized local inputs, using fresh output paths:

```text
python reproduce.py --predictions PREDICTIONS --frozen-root FROZEN --source-root AUTHOR_STYLE --output BALLOTS.json
python reproduce-panel.py --predictions PREDICTIONS --frozen-root FROZEN --source-root AUTHOR_STYLE --aggregate BALLOTS.json --output PANELS.json
```

Both commands were checked against the retained local inputs; outputs matched the two committed aggregate files byte-for-byte. The predictions freeze predates the local preference projection. All source and participant-level material remains private. This dataset's prior exposure and its native backend identity are not established by these comparisons.
