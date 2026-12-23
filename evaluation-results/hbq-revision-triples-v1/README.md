# Revision utility: comparing both edits with their original

## Frozen development comparison

A separate follow-up to the [original study](../cwr-ai-revision-utility-p5-v1/README.md)
and [partial repeats](../hbq-revision-utility-later-cycles-v1/README.md).
All 12 published AI drafts and their 24 existing edits; no confirmation
texts. The eight stories and poems form the primary set. Keep all four
excerpts separate because their generic editor had a documented execution
exception. No completion of the historical two-endpoint design is implied.

[Prompt, schema and schedule](design.py): run `python -B design.py`;
plan SHA-256 `c6f1865115a60134db67eb5c8cc71a922637cad42c5079cca53397518485006f`.
Use the same original, brief, title and context, with the two unlabeled
edits shown in both orders twice. Use separate current-account GPT-6.1
Sol high sessions, tools off, no added sampler controls. One call per
slot; no retries or replacements. Require 48 distinct locally verified
sessions before analysis. Mark an edit assessment unsupported if its
nonempty quote isn't an exact substring of that edit. Exclude the whole
comparison from the primary endpoint if either quote fails or choice
is unclear. Report missingness and retain all attempts.

**Primary:** count roots where all four comparisons prefer the same
edit after decoding order. Split other roots into all ties, mixed and
incomplete. Also show all choice counts, agreement at fixed order across
repeats and after swapping order within each pass, separating strict
reversals from ties. One vote per root for a consistent preference;
show bounds assigning all unresolved roots to either side. No
population or promotion claim from eight clean roots.

For each edit report improvement, voice retention and new defect flags
relative to the original. Count a useful edit only if all four readings
find improvement, kept voice and no new defect. Show results by form,
clean subset and full set. Unclear fields cannot establish usefulness.
The prompt does not reveal target critiques; intended issue resolution
requires separate evidence. Quote matching checks location, not meaning.
All ratings come from one model family also involved in editing, with
the original always first. They cannot establish human preference.
