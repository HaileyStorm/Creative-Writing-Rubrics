# TTCW14: a finite-cohort oracle repair-budget frontier

On the already analyzed 490 expert-majority story/test cells, the historical
TTCW14 comparator matched 325 references. Always-NO matched 417; always-YES
matched 73. Even perfectly correcting every observed error in the four most
error-heavy tests, while preserving all other decisions, reaches only 409/490.
The first budget whose optimistic ceiling strictly exceeds always-NO is five
tests, at 423/490. This is a bound on this finite cohort under an explicit
correction-only model, not measured performance of a candidate repair.

The previously discussed tests 12 and 13 form the error-maximizing two-test
pair. Together they contain 52 observed errors, all false positives. Perfect
repair of both would reach 377/490 (76.9388%), still 40 matches below always-NO's
417/490 (85.1020%). At least 93 net additional correct cells are needed to
strictly exceed that constant on the assessed intersection.

## Complete frontier

Every row keeps **all fourteen tests** and the same 490-cell denominator.
The budget counts the tests on which the oracle corrects every observed error;
it does not delete those tests. No test is removed for lacking a reference class.

| Perfectly repaired tests | Maximum observed correct / 490 |
| ---: | ---: |
| 0 | 325 |
| 1 | 356 |
| 2 | 377 |
| 3 | 393 |
| 4 | 409 |
| 5 | 423 |
| 6 | 437 |
| 7 | 450 |
| 8 | 459 |
| 9 | 468 |
| 10 | 476 |
| 11 | 481 |
| 12 | 485 |
| 13 | 488 |
| 14 | 490 |

The report retains exact numerator/denominator objects and both fixed controls.
It also records one maximizing set for each budget, using test ID to resolve
equal error totals. Those sets are chosen using exposed outcomes. They are not
prospective candidate selections, and no future study should claim they were
chosen independently of these targets.

## Definition and verification

Let e_t = FP_t + FN_t for test t and B = 325 be the observed correct count.
For any set S of exactly k tests, its correction-only oracle count is:

    B + sum(e_t for t in S)

The ceiling is the maximum over all fourteen-test subsets of size k. Sorting
the fourteen nonnegative error totals gives this maximum. The independent
`verify_frontier.py` imports no analyzer and checks it by exhaustive enumeration
of all 16,384 subsets, including the supplied maximizing sets and exact fractions.

This oracle assumes every selected error can be fixed without changing any
correct decision, any other test, applicability, coverage or missingness. Actual
wording or prompt changes need not behave this way. A global change may affect
more tests than its wording mentions. Five is consequently an optimistic
minimum budget under this model, not a recommendation or sufficient real repair.

Only the expert-majority view is analyzed. An individual-ballot oracle is not
asserted: one shared binary prediction cannot necessarily satisfy disagreeing
assessors simultaneously.

## Denominators and limits

The fixed plan contains 36 stories and fourteen tests, or 504 story/test cells.
The prior analysis assessed 35 stories on every test, giving 490 cells. The
remaining story contributes fourteen unassessed cells, not fourteen independent
missing stories. They remain missing; this package supplies no 504-cell accuracy
estimate, fills no missing outcomes and enlarges neither constant's denominator.

This is retrospective, outcome-informed analysis of already-open development
evidence. The majority is derived from three existing expert ballots per cell;
shared stories, twelve plot groups, tests and assessor codes create dependence.
Neither 490 cells nor the 16,384 enumerated subsets are independent observations.

The result concerns the TTCW14 concise-evidence comparator, not the canonical
full CWR score or a current-model qualification. Raw accuracy and balanced
accuracy answer different questions; these ceilings concern raw accuracy only.
They establish no causal mechanism, improvement in human alignment, nonexpert
result, population claim, confidence interval, independent confirmation or rubric
promotion. A stronger expert/nonexpert comparator claim still needs an appropriate
prospective matched study with frozen prediction and reference boundaries.

## Inputs and reproduction

Per-test model match totals and assessed denominators were previously public.
The detailed per-test confusion matrices supplied here are newly disclosed
aggregate projections of the previously completed local fixed-control analysis.
They are not newly collected human labels or independently authenticated
individual records.

The included `input-projection.json` contains fourteen per-test aggregate
confusions and pooled totals, with no story identities, individual targets,
model outputs, source prose, assessor identifiers, private source locations or
nested private-input commitments. It was projected from the previously completed
local fixed-control aggregate, SHA256
`f90d4368f44aed2d97243afa6294c294956a3654333e40b23331e6e5ca7e4130`,
whose completed terminal has SHA256
`e6750afede5937a78c1ad8c345f15890079ab199dca567ebd50469fb347560da`.
The projection SHA256 is
`dc673d9b069a8b557b9f1e511fbf80f1574ff50d8f68b688f4cf3b544114bc4e`.

Public recomputation can verify the supplied aggregate counts to the frontier.
It does not independently authenticate the earlier private extraction or native
admission. No target records or historical project scripts were opened or run
for this descendant calculation. No research provider was contacted.

From this directory, supply a fresh absolute direct-child output path:

```text
python -B analyze.py --output <ABSOLUTE_THIS_DIRECTORY>/reproduced-run-01
python -B verify_frontier.py --run <ABSOLUTE_THIS_DIRECTORY>/reproduced-run-01
```

Python's standard library is sufficient. Existing output is refused and retained.
The included completed `run-01` report SHA256 is
`e77db9bfcbaf843af63f4c527c7b528f64d26ec2fdd77a6ed2adf64511e3c98a`.
Its terminal binds the report, input projection and analyzer bytes. This package
is an unpushed aggregate-only publication candidate; it grants no permission to
redistribute underlying private records.
