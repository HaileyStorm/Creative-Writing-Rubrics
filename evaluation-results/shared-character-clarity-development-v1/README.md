# Shared-Character clarity: matched development comparison

On 12 previously selected five-sentence stories, a seven-criterion clarity
arm and the previously collected full CWR, direct-judge and word-count
predictions were compared with existing reader clarity ratings. Of 66 story
pairs, one was tied in the reader reference; all five scores were available
for the remaining 65 strict pairs. A correct direction earns one point, a
predicted tie half a point, and an opposite direction zero.

| Method | Half-credit agreement on the same 65 pairs |
| --- | ---: |
| Seven-criterion canonical score | 89/130 (68.5%) |
| Seven-criterion confidence heuristic | 51/65 (78.5%) |
| Full CWR score | 48/65 (73.8%) |
| Direct judge | 101/130 (77.7%) |
| Word count | 38/65 (58.5%) |

The confidence heuristic assumes each reported confidence is the probability
that its YES/NO verdict is correct. That assumption has **not** been
calibrated. Its observed advantage over the seven-criterion canonical score
is 1/10; its advantage over the direct judge is 1/130, or half a pair-credit
across the 65 pairs. The seven-criterion and full-rubric conditions use
different prompts and scopes. These results do not isolate the effect of any
single wording or establish that confidence is calibrated.

This is an outcome-informed development follow-up. The research task had
already read the selected reference ratings before the new arm ran. Pairs
share stories and possibly readers; author, source exposure and model
pretraining dependence are uncertain. These are descriptive comparisons,
not 65 independent observations, a confidence interval, independent human
confirmation, or a reason to promote a scoring rule. Existing human ratings
are the reference; no new human judgments were collected.

The new arm's original 12-call session joined successfully. Its initial
offline freezer could not read the launcher's byte-and-hash-only evidence
descriptors; a separately versioned reader corrected the fixed local file
bindings and replayed the saved records before this reference comparison.
No grading request was resent. Local receipt replay and a transcribed join do
not independently authenticate provider identity or remote settlement.

[aggregate.json](aggregate.json) is an aggregate-only projection. Run
`python project.py OLD_ANALYSIS OLD_FREEZE CLARITY_ANALYSIS CLARITY_FREEZE`
with the four retained private inputs to reproduce it. The projector checks
their hashes, 12 matching text identities, selection and reference bindings,
and complete common-pair denominators. It does not reproduce the original
source extraction or provider calls. Private texts, reader records, individual
predictions and verdicts are not published here.
