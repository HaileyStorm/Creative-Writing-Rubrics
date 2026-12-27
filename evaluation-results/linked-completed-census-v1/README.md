# Partial census of completed study records

## Reservation chain and twenty-two recent runs

The [new snapshot](capacity-prefix.json) covers **6,705 reservation
records**, positions 35–6739 across 110 study directories. These are not
6,705 completed judgments. Every consecutive predecessor hash matches.
Position 35 also links to the separate position 34 commit and its intent.
That commit says `COMMITTED_NO_PROVIDER`; it does not establish what
happened after allocation. Positions 1–33 are outside this check.

| Recent run | Positions | Completed | Distinct prompt hashes within run |
|---|---:|---:|---:|
| [Poetry criterion probe](../hbq-revision-criterion-probe-v1/README.md) | 4916–5011 | 96 | 48 |
| [Reader imagery](../hbq-graded-imagery-41-20261223/README.md) | 5012–5134 | 123 | 123 |
| [Same imagery repeated](../hbq-graded-imagery-41-20261223/REPEAT.md) | 5135–5257 | 123 | 123 |
| [Context cross](../hbq-imagery-context-cross-v1/README.md) | 5258–5281 | 24 | 12 |
| [Detail cross](../hbq-imagery-detail-cross-v1/README.md) | 5282–5329 | 48 | 24 |
| [Revision triples](../hbq-revision-triples-v1/README.md) | 5330–5377 | 48 | 24 |
| [Revision targets](../hbq-revision-targets-v1/README.md) | 5378–5401 | 24 | 24 |
| [Imagery swap](../hbq-imagery-swap-v1/README.md) | 5402–5417 | 16 | 16 |
| [Imagery inference](../hbq-imagery-bridge-v1/README.md) | 5418–5457 | 40 | 24 |
| [Same-object imagery](../hbq-imagery-feature-v1/README.md) | 5458–5505 | 48 | 24 |
| [Italian metaphor context](../literary-metaphor-context-v1/README.md) | 5506–5681 | 176 | 88 |
| [Revision triage](../hbq-revision-triage-v1/README.md) | 5682–5713 | 32 | 16 |
| [Sensory increment](../hbq-imagery-increment-v1/README.md) | 5714–5745 | 32 | 16 |
| [Seven-word controls](../hbq-control-imagery-transfer-v1/README.md) | 5746–5907 | 162 | 81 |
| [Scripts and nonfiction](../hbq-script-nonfiction-v1/README.md) | 5908–6099 | 192 | 96 |
| [Two imagery links](../hbq-imagery-two-links-v1/README.md) | 6100–6163 | 64 | 32 |
| [Nonfiction repairs](../hbq-nonfiction-repair-v1/README.md) | 6164–6259 | 96 | 48 |
| [Character knowledge](../hbq-knowledge-order-v1/README.md) | 6260–6355 | 96 | 48 |
| [Competing witnesses](../hbq-knowledge-transfer-v1/README.md) | 6356–6451 | 96 | 48 |
| [Distant events](../hbq-knowledge-distance-v1/README.md) | 6452–6547 | 96 | 48 |
| [Voice preservation](../hbq-voice-preservation-v1/README.md) | 6548–6643 | 96 | 48 |
| [Voice crossover](../hbq-voice-crossover-v1/README.md) | 6644–6739 | 96 | 48 |

The 1,824 locally completed positions have 1,824 distinct recorded sessions
but only 1,046 distinct response byte strings and 936 distinct prompt hashes.
888 prompts occurred twice; 48 occurred once. The two 123-call runs share
their prompts. Content deduplication would discard planned observations.
The two 123-call runs include 82 six-question CWR requests with 466 YES,
10 NO and 16 not applicable answers. These 492 answers are not 492 calls.

The remaining 4,881 earlier reservations receive no completion inference
here. There are 21 separately retained hold markers in the snapshot;
18 link to a latest allocation and three lack that link. None authorizes
automatic resend or releases capacity. A marker need not identify a
failed position or represent exactly one failure. Do not add these counts
to the six overlays below: historical studies may overlap.

Run `python -B capacity_prefix.py PRIVATE_STUDY_ROOT IMAGERY_PROJECTIONS METAPHOR_PROJECTION_JSON CONTROL_PREDICTIONS_JSON`
with the retained inputs. The [reader](capacity_prefix.py) checks direct
non-fixture study directories, numbered capacity files in range and
one-level hold markers in those directories. A changed snapshot fails
closed. The recent join checks terminal and response commitments, schema
bytes, admission or completion markers and recorded Sol/high sessions.
For positions 5402–5505 it checks the public slots, prompt hashes
and projected scores against saved reservations and response files.
For 5506–5681 it checks the corresponding private projection against
all 88 direct judgments and 88 sets of four answers.
For 5682–5713 it matches 124 public numbered decisions to the 32 saved
responses after removing explanations.
For 5714–5745 it matches both scores and the quoted line in all 32 responses.
For 5746–5907 it checks all 162 projected scores against saved responses
without exposing evidence text, and verifies source, presented text,
session and response hashes against the frozen private projection.
For 5908–6099 it matches all 128 packets and 64 direct ratings, including
line locators, to the public slots and prompt hashes.
For 6100–6163 it matches all 64 numeric projections after removing the
quoted line and explanation.
For 6164–6259 it matches all 96 nonfiction judgments to the public
slots, prompt hashes, scores and any line pointers.
For 6260–6547 it checks all 288 verdicts and citation pairs against
the saved responses, slots and prompts.
For 6548–6643 it matches all 96 voice decisions and main cues.
For 6644–6739 it matches all 96 paired edit choices.
A separate traversal of saved response files matched session, byte,
prompt-frequency and verdict totals. This relies on prior study-specific
replays; it does not reauthenticate providers, establish current scoring
compatibility, or inspect human ratings. Private inputs are not distributed.

## Earlier six overlays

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
