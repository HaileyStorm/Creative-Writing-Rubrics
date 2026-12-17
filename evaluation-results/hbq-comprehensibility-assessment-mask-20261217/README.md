# Comprehensibility: sensitivity to assessed questions

The optional confidence projection averages only the criteria a report
assessed. Two reports can therefore have different denominators and different
content behind their values. We examined four previously evaluated panels using
the exact saved model score reports, without reading human-reference labels or
making new model calls. This is a post-result diagnostic, not independent
confirmation or a measurement of human alignment.

Of 217 saved score files, one Next Chapter report had no usable frozen
projection. The remaining 216 frozen fractions were reproduced exactly. Of
these, 71 assessed all seven questions, 144 assessed six, and one assessed
five. All 145 partial reports left `intentional_difficulty` unassessed: 94
marked it not applicable and 51 could not assess it. One of those also marked
`transitions` not applicable. These states have different meanings and should
not be treated as failures.

For each pair in a panel, the table compares the original two projections with
projections recalculated on that pair's common assessed questions. Shared
question weights were equal in the saved inputs. A strict reversal means two
unequal original values reversed their order; strict-to-tie means they became
equal. Counts include all story pairs, including different contexts; pairs
are dependent, not independent trials.

| Panel | Reports | Different-mask pairs | Strict reversals | Strict to tie |
| --- | ---: | ---: | ---: | ---: |
| CoheSentia reserve | 49 | 444 | 8 | 9 |
| CoheSentia follow-up | 32 | 256 | 5 | 0 |
| Plot-guided | 40 | 76 | 2 | 0 |
| Next Chapter | 95 | 2,267 | 49 | 3 |

In Next Chapter, 79 different-mask pairs shared the same population and
context; none reversed or became tied under this comparison. The 49 reversals
above must not be described as within-context reversals. Across panels,
same-mask comparisons did not change and no original ties became strict.

One CoheSentia follow-up pair illustrates the mechanism: the original
report-specific fractions are 71/100 and 53/76, respectively. Restricting
both to their six shared assessed questions changes them to 71/100 and
1301/1700, reversing the order. The first report marked intentional difficulty
not applicable; the second assessed it. This demonstrates sensitivity to
assessment, not which ordering better reflects readers.

The new optional `--compare` operation calculates this same common-question
sensitivity. A common subset can omit relevant material, and different pairs
can use different subsets, so pairwise results need not form a transitive
ranking. Equal question IDs and weights do not make different contexts, judges,
or confidence scales comparable. The feature remains experimental and does
not change canonical scores or validate a rubric.

## Reproduction

`aggregate.json` records only aggregate results. `analyze.py` takes the
private visualization root as its one argument and reads four saved prediction
manifests and their score files. It checks the exact manifest and score hashes,
reproduces each available frozen fraction with exact arithmetic, and reports
only aggregate counts. The inputs remain private and are not included in this
repository. The script does not inspect the human-reference files. To reproduce
on the original host, run `python analyze.py PRIVATE_VISUALIZATION_ROOT`.
The score-report and manifest hashes establish byte identity, not authenticity
or evidence that any comparison reflects human judgment.
