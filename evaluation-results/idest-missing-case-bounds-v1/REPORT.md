# IDEST: how much could the held story change pair credit?

The absent story cannot erase the seven-leaf CWR diagnostic's observed
shortfall against the saved direct comparator. Even giving CWR the most
favorable individual contribution on all 23 unevaluated pairs, its
full-panel gap is at most **−7.48 percentage points**. Against inverse
length the bounds cross zero; these aggregate counts do not establish
whether a coherent completion could reverse the result.

| CWR minus comparator | Observed gap, 251 strict pairs | Outer bounds with the missing case |
| --- | ---: | ---: |
| Direct | −87/502 (−17.33 pp) | −133/548 to −41/548 (−24.27 to −7.48 pp) |
| Inverse length | −31/502 (−6.18 pp) | −77/548 to 15/548 (−14.05 to +2.74 pp) |

The [published IDEST result](https://github.com/HaileyStorm/Creative-Writing-Rubrics/commit/77192c8dab622f89db448d12942bc7365db88973)
contains 24 planned stories and 23 with observed comparisons. Two of
their 253 pairs have tied reader means and always stay excluded.
On the remaining 251, CWR, direct and inverse length earn total
credits 122, 165.5 and 137.5, respectively, with half credit for a
prediction tie.

Let `k` of the held story's 23 new comparisons have strict reference
directions. The other `23−k` pairs are reference ties and are excluded.
Both methods then share denominator `251+k`. On every new strict pair
the two method credits each lie in {0, 1/2, 1}; their difference lies in
[−1, 1]. If `D` is the observed difference in total credits, the full
strict-pair credit gap is therefore in
`[(D−k)/(251+k), (D+k)/(251+k)]`. The lower endpoint is nonincreasing
and the upper endpoint nondecreasing in `k`, since `|D|≤251`.
Both outer endpoints use `k=23`, denominator 274. The bounds allow
independent per-pair credit choices and need not be attainable by any
single held CWR, direct, inverse-length and reference score.

The relaxed denominator ranges from 251 to 274 if every new tie flag
can vary independently. If reference ties mean exact scalar equality, then for a completed held story with one scalar
reader mean, the denominator is more tightly bounded by 272–274:
two existing tied pairs imply two separate size-two equality classes
(a size-three class already has three tied pairs). The held value can
join at most one class, tying at most two old stories. This aggregate
restriction does not change the displayed bounds because they occur at
23 strict new pairs. The JSON gives separate bounds for 21, 22 and 23
new strict pairs.

These are descriptive bounds on the planned panel. The held predictions
and reader rating remain missing; no case-level value was accessed,
estimated, or admitted. They are not a significance test, a confidence
interval, a claim about human raters, or a population result.

```
python -B bounds.py <published-aggregate-counts.json> --output <new-aggregate.json> --check
```

The standard-library reproducer checks the published count file's exact
SHA-256, writes only aggregate results, and independently enumerates a
small invented set of reference ties and half-credit conditions when
`--check` is supplied.
