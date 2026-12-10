# Repeatability and verdict prevalence in a synthetic TTCW comparison

This is a post-hoc arithmetic view of the already published [synthetic TTCW stress test](../ttcw-procedure-products-synthetic-stress-v1/README.md). It uses only that package's disclosed repeat transition counts. It does not add judgments, inspect story text or establish literary correctness.

| Available repeat comparisons | Historical | Procedure-products candidate |
| --- | ---: | ---: |
| Planned / available | 112 / 98 | 112 / 98 |
| Agreement, including abstention | 82/98 | 86/98 |
| Matching YES or NO | 80 | 74 |
| Matching CANNOT_ASSESS | 2 | 12 |
| Nominal kappa, including abstention | 0.690 | 0.793 |

Nominal kappa compares observed agreement with agreement expected from the two repeats' observed category margins. It treats YES, NO and CANNOT_ASSESS as categories; it does not assess whether abstaining was warranted. The candidate's kappa and raw agreement are higher in this sample, alongside more repeated abstentions and fewer repeated assessed judgments. Neither statistic establishes better judgments, human alignment or a general reliability ranking.

The 98 comparisons per arm come from seven available synthetic story variants, not 98 independent texts. Tests within a story and variants within a family are dependent. Fourteen planned repeat comparisons per arm remain missing. The arms also differed in packaging and context; this is not an isolated causal test. See the source report for collection and semantic-audit limitations.

From the repository root, run:

```sh
python -B evaluation-results/ttcw-repeat-prevalence-sensitivity-v1/recalculate.py
```

The script reads the source package's public `aggregate-counts.json` and prints the two repeat margins, agreement and kappa. This reproduces arithmetic from disclosed counts; it does not reproduce collection, verify the underlying records, or use private research inputs. A kappa is returned as null if the observed margins make its denominator zero.