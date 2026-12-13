# Arabic poetry stopped-prefix verdict census

This census summarizes the saved CWR verdicts for the ten completed poems in a planned 25-poem Arabic poetry development pilot. The pilot stopped on an incomplete model attempt; the other 15 planned cases are not represented. It adds no judgments or human labels and does not change the held attempt. The source comprises two of the five planned prompt groups, so the prefix is selected and potentially dependent.

Each completed verdict bank contains the same 95 compiled criteria: 64 domain, two hard gate, 18 penalty, and 11 supplemental. The 950 saved verdicts have these counts:

| Criterion role | YES | NO | NOT_APPLICABLE | CANNOT_ASSESS |
| --- | ---: | ---: | ---: | ---: |
| Domain | 299 | 303 | 34 | 4 |
| Hard gate | 20 | 0 | 0 | 0 |
| Penalty | 92 | 53 | 31 | 4 |
| Supplemental | 70 | 6 | 34 | 0 |

The criterion about avoiding underdevelopment was marked CANNOT_ASSESS three times; semantic repetition was marked CANNOT_ASSESS twice. Three criteria were marked NOT_APPLICABLE in all ten cases: stanza/section relations, long-range narrative repetition, and disclosure of incomplete status. The long-range criterion explicitly applies to longer scopes. These are leads for examining applicability and context; neither inapplicability nor inability to assess establishes an error. No causal explanation or score change has been established.

`census.json` gives the four-state counts for each criterion and ranges of per-case state totals. The counts are repeated criteria within ten model judgments, not 950 independent votes. They do not establish human alignment, validity, reliability, population coverage, or grounds to promote a candidate. The saved scores were SCORED with VALID hard gates; this census checks saved file bindings and membership but does not replay or authenticate the original native model calls.

## Reproduction

Run `python stopped_prefix_verdict_census_v1.py --root PRIVATE_PILOT_DIRECTORY --output NEW_OUTPUT.json`. The generator reads the private, hash-bound plan, stopped record, previous aggregate, compiled bundle, completed score files, and verdict JSONL files. The private inputs are not distributed. The output contains criterion identifiers and aggregate counts; it excludes poems, rationales, individual case verdicts, and human ratings. It uses exclusive creation so an existing output is not overwritten.
