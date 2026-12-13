# Sensitivity of the Shared-Character comparison

In the [12-story development comparison](../shared-character-matched-development-v1/REPORT.md), CWR's pairwise credit for reader interestingness exceeded the direct judge's by 2/21 (9.52 percentage points) over 63 pairs with distinct reader means. Each comparison uses the common set where CWR, the direct judge and word count are all available. Pairwise ties receive half credit.

Removing one story and all its pairs leaves a positive difference for each of the 12 possible removals. The smallest is 3/104 (2.88 points) and the largest is 2/13 (15.38 points); the reduced comparisons have 52 or 53 usable pairs. Removing all three examples from one condition at a time yields differences of 3/34 without human-written stories, 13/68 without reordered stories, 3/34 without randomly replaced last sentences, and zero without same-setting replacement stories. Each reduced comparison has 34 usable pairs.

These are overlapping, descriptive analyses of a selected sample, not confidence intervals or estimates of population performance. Condition groups contain different stories rather than matched interventions; the results do not establish that a condition caused the observed difference. The original comparison already showed 5/10 CWR agreement within conditions. Pairs share stories, reader identity and exact display remain unknown, and the original report's exposure and source-read limitations still apply. No new judgments, reader labels, model calls, human validation, or candidate promotion resulted from this analysis.

`aggregate.json` contains the summaries. The local analysis reread the complete reference CSV, including nonselected fields transiently; it used the same frozen predictions, original source bindings and previously opened reader ratings. Individual source data and predictions are not published. `reproduce.py` checks the reported arithmetic from the aggregate; recovering the per-pair outcomes requires the retained private inputs.

## Direct-judge ties

Of the same 63 common pairs, the direct judge gave a tied interestingness rating on 24. CWR matched the reader direction on 16 of those pairs and opposed it on 8; direct ties receive half credit, giving CWR a 1/6 credit advantage in that subset. On the 39 pairs with a directional direct rating, CWR matched 30 and direct matched 28, a 2/39 advantage. Four of the six net pair credits in the overall difference came from the direct-tie subset.

This is a post-hoc partition defined by the comparator output; pairs share stories and readers may overlap. It does not show that ties caused the gap, establish independent performance or imply a general ranking. The original local analysis reread the entire reference CSV; only aggregate counts are published. `reproduce_direct_ties.py` checks the published arithmetic, not the underlying private source matching.
