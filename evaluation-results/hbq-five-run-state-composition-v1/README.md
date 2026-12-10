# Five-run leaf agreement by state

This supplement decomposes the published [five-run, one-story study](../the-part-that-arrives-first-repeatability/established-v4/README.md). It uses the same 178 HBQ-RS leaf-label series and ten unordered run pairs per leaf; it does not change the original results. The row in the matrix is the lower-numbered run, and the column the higher-numbered run.

| Earlier / later | YES | NO | CANNOT_ASSESS | NOT_APPLICABLE |
| --- | ---: | ---: | ---: | ---: |
| YES | 1,387 | 21 | 6 | 4 |
| NO | 43 | 81 | 0 | 1 |
| CANNOT_ASSESS | 1 | 0 | 100 | 2 |
| NOT_APPLICABLE | 3 | 1 | 3 | 127 |

The published 1,695/1,780 matching pairs include 1,387 YES/YES, 81 NO/NO, 100 CANNOT_ASSESS/CANNOT_ASSESS and 127 NOT_APPLICABLE/NOT_APPLICABLE pairs. Thus 227 of 1,695 matches involve two non-binary states. Among the 1,532 pairs where both runs gave YES or NO, 1,468 match (95.82%); conditioning on both runs being assessed selects a different denominator and is not a measure of accuracy or an estimate of how an intervention would change agreement.

Across all 890 individual leaf labels the counts are 713 YES, 57 NO, 53 CANNOT_ASSESS and 67 NOT_APPLICABLE. These are repeated measurements on one story; the ten pairs for a leaf share five runs and are not independent observations. Repeated inability to assess and repeated inapplicability are retained as their own states, never recoded as NO. The results do not establish judgment correctness, evidence quality, human alignment or reliability on other works.

Reproduce from the repository root:

```console
python evaluation-results/hbq-five-run-state-composition-v1/decompose.py evaluation-results/the-part-that-arrives-first-repeatability/established-v4/results/hbq-leaf-repeatability.json
```

The script checks the exact public source hash, computes the four-state matrix and reproduces the original reported pair denominator and agreement. Its input is the published leaf series; it does not replay the historical model, authenticate the original sessions, or independently validate the judgments. The study's original comparator retries and other limitations remain as stated in its report.
