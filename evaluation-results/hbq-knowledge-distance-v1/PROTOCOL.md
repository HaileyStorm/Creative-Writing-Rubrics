# Can the judge link distant passages without a missing-citation cue?

The [previous transfer](../hbq-knowledge-transfer-v1/README.md) gave
linked three more strict successes, two attributable to citation
choices when acquisition was absent. Here both prompts must supply
two different citations on every response. Both events always appear.
Reuse the registry question, focus constraint and instruction contrast.

Two original AI-authored stories, two facts each. Change only the
acquisition timestamp for one fact: before use (YES), after (NO),
or an interval spanning use (CANNOT_ASSESS). Keep the other fact
consistent. Independently exchange the acquisition and use paragraphs.
Sixteen paragraphs per story; 577–741 whitespace words between target
paragraphs excluding numbers. Each story has a shared consistent text
for its two unswapped questions. Count 22 texts, not 24 independent
works. No prior notes, grades, human references or retrieved passages.

Two passes in prompt-hash order. Current-account gpt-6.1-sol high,
no tools, distinct sessions, serial first attempts only. 48 prompts
twice. Stop on failure or ambiguity; no replacement or partial analysis.

Primary: count fact × timing conditions with all four verdicts correct
(two orders × two readings). Separately require the unordered pair of
target paragraphs throughout for evidence success; joint needs both.
Compare cited scene identities across swaps. Report counts per story,
paired differences and range leaving one story out. Do not treat the
questions as independent stories or infer population precision.
Compare always choosing a constant verdict, display order for the two
events and the first literal occurrences of first/knew for citations.
Report verdict transitions, matched binary drift, endpoints, missing
ranks, ties and reversals of consistent vs contradictory versions as
[before](../hbq-knowledge-order-v1/PROTOCOL.md).

Require linked to win on verdicts in each story, reach ≥10/12 joint,
lose no verdict conditions in any timing state and have no fewer joint
successes per story. Otherwise stop advancing this instruction alone.
A pass justifies further evaluation, not a default change. This tests
distant evidence in short fiction, not chapter or novel coverage.
