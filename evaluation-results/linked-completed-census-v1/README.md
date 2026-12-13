# Partial census of completed study records

This snapshot links retained request and criterion metadata for six selected
study overlays. It is a partial inventory, not a count of the whole research
program. The source-bound aggregate is in [aggregate.json](aggregate.json).

| Study overlay | Recorded completed request positions |
| --- | ---: |
| OpenMEVA | 400 |
| IDEST | 46 |
| Four-root | 12 |
| Shared-Character | 192 |
| Friction | 64 |
| Sigma | 204 |
| **Total** | **918** |

The 918 positions include 9,223 criterion occurrences across 201 distinct
criterion IDs and 884 distinct saved prompt hashes. A criterion may recur in
multiple requests; a distinct prompt hash is not evidence of an independent
observation. The counts include different kinds of CWR and direct-comparison
requests; their underlying evidence records are not all the same kind.

One separately indexed IDEST position is held, unadmitted and marked no-resend.
It is excluded from the completed counts. This is not a count of all held or
unknown work: other records and studies are outside this snapshot. Do not add
these figures to other inventories without resolving their overlap.

Positions and retained source hashes do not establish physical transmission
counts, original provider identity, remote settlement, independent samples,
human alignment, or a release decision. This projection does not replay native
receipts or include private case-level metadata, text, ratings or verdicts.

To reproduce the aggregate, run `python project.py PRIVATE_CENSUS.json` with
the retained private `completed-and-held-index-v2.json`. The script checks its
SHA-256 before emitting only the aggregate fields. The earlier private census
chain binds the included saved evidence and can regenerate that input; the
input itself is not published. A reader without access to those private records
can inspect the aggregate but cannot independently reproduce it from this
repository alone.
