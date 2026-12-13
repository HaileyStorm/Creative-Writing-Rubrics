# IDEST: why the seven-leaf score tied

The frozen scorer reproduced the saved numerical score surface for all 23 completed cases. Twenty-one scores are exactly 100; two are exactly 1500/17 (reported as 88.2353). There are 211 score ties among all 253 completed-case pairs, and **none comes from rounding**. This denominator is before reference filtering; it is not the primary reader comparison's 251 pairs.

| Leaf | Weight | YES | NO | CANNOT_ASSESS | NOT_APPLICABLE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sentence meaning | 1.5 | 23 | 0 | 0 | 0 |
| Referents | 1 | 22 | 1 | 0 | 0 |
| Local sequence | 1.5 | 23 | 0 | 0 | 0 |
| Global sequence | 1.5 | 23 | 0 | 0 | 0 |
| Transitions | 1 | 22 | 1 | 0 | 0 |
| Intentional difficulty | 1 | 2 | 0 | 0 | 21 |
| No drift | 2 | 23 | 0 | 0 | 0 |
| Total | | 138 | 2 | 0 | 21 |

There are four raw state patterns. Nineteen cases passed every applicable leaf, with controlled intentional difficulty marked not applicable. Two passed all seven. They all score 100 because the scorer excludes not applicable weight from both sides. The two non-ceiling cases each had exactly one failed unit of weight among 8.5 applicable units, one on referents and one on transitions. Their failures occurred in different cases but are equal in this scoring rule.

Of the 211 ties, 172 share identical raw state patterns and 39 combine different patterns with equal exact scores. The latter include 38 cross-pattern ties at the ceiling (19 × 2) and one equal-weight defect tie. Reweighting the existing six applicable all-YES leaves cannot separate the ceiling cases; giving extra credit for intentional difficulty would change the construct and turn applicability into a preference. Higher numeric precision likewise cannot help.

## Smallest useful next experiment

Keep the seven binary leaves as checks for observable breakdown. Test a separately versioned **recoverable reading friction** diagnostic: distinguish a referent or transition that is immediately clear from one that takes a local reread but is then resolved, and from one that remains unresolved in the supplied scope. Require the judge to point to the cue and, for a recoverable case, where resolution occurs. Do not count purposeful delayed disclosure as accidental friction.

Use fresh AI-authored matched variants with a prespecified expected order: change one cue while holding plot, facts, length as closely as possible, and language fixed. Include clean versus recoverable, recoverable versus unresolved, and a deliberate delayed-disclosure control. Blind order and grade each variant independently; check manipulation plausibility by agent review, and measure discrimination and repeatability without tuning on the IDEST reader means. This would test whether the new construct detects friction that the binary adequacy checks intentionally collapse. It would not show improved human alignment; that would require separate evidence.

## Evidence boundary

Run `python -B analyze.py` only when `aggregate.json` is absent; the script will not overwrite it. The analyzer binds the exact saved join/start/terminal, continuation and original plans, retained prediction freeze, settled accepted checkpoint, case verdict bank and score, original bundle and registry, and exact frozen `core.py`. It checks replayed score-bearing fields using redacted verdict objects and independently recomputes each score as an exact ratio. `aggregate.json` contains source commitments, leaf-state and score counts, and no case rows.

The original held case 1, raw story files, selected reader means, raw direct responses, provider receipts, prompts and rollouts were not opened. Saved verdict and score JSON includes evidence text; its bytes were read and decoded only to establish artifact equality and state counts. No evidence text was displayed or used to interpret the decisions. The replay qualifies local scoring, not native or semantic admission, and cannot separate the effects of source screening/range restriction, judge threshold behavior, or construct differences. This standalone module is not a test of ordinary whole-CWR quality.

See the [matched IDEST development report](../idest-comprehensibility-development-v1/REPORT.md). The source replay requires the separately retained private artifacts in the relative directory layout specified by the script.
