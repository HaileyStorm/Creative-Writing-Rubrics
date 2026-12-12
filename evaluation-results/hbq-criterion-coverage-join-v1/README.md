# Reproduce a criterion coverage join

This tool joins the saved PsychDepth checkpoint census to a historical criterion-coverage index by question ID string. It verifies the caller-supplied index hashes and each saved score-report hash, then checks that every case's score questions match its indexed batch positions. It emits per-criterion state counts and historical cohort names as JSON on stdout.

```text
python join_criterion_coverage.py --checkpoint-index CHECKPOINT.json --checkpoint-sha256 HASH --historical-index HISTORICAL.json --historical-sha256 HASH --score-root SCORE_ROOT > coverage.json
```

The expected score layout is `SCORE_ROOT/case-NNN/cwr-run/score.json`. The private input indexes and score reports are not distributed here. The caller must use authorized inputs and protect the output. Hashes check consistency against supplied commitments; they do not authenticate the origin of the reports.

On the retained, previously qualified 51-case development snapshot, the tool reproduced 9,078 recorded criterion positions across 178 ID strings; all 178 also occur in the historical index's 277-string union. It does not establish that matching IDs have the same wording, activation, context, scoring or version. The cohorts can overlap, and positions are not necessarily independent votes or physical provider contacts. This selected join is not a complete project census, a new judgment, human validation or evidence of provider settlement.

## Poetry and fiction coverage

A separate saved poetry snapshot contains 84 scored criterion ID strings across 11 completed poems: 924 scored positions and 121 supplemental positions. One of 12 selected cases remains failed and excluded. Sixty-one poetry ID strings appear in both the selected PsychDepth fiction and historical indexes; 23 appear in neither. Matching strings do not establish equivalent definitions or contexts, and these counts do not represent independent votes or provider contacts.

`portable_poetry_join_v1.py --poetry POETRY.json --fiction FICTION.json --historical HISTORICAL.json` reproduces the local per-ID join from its three hash-bound private aggregate indexes. The inputs and detailed output are not distributed. This is a partial historical census, not a new evaluation or proof of provider identity or settlement.
