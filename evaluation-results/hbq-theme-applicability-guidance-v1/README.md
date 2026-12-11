# Experimental theme-applicability guidance

Status: development proposal only. This does not edit or reinterpret historical verdicts, change the canonical rubric, or establish that the guidance improves agreement or literary judgment. The target is `craft.narrative.theme_and_subtext.open_questions` in CWR source commit `a50f04a143ea9e950cc4c58323c82f4568825c56`, module file SHA-256 `1cb085ae1a0c767c7c0c7825bb23a43d623764c75cbc29d256904545f1aa51b4`. The original question asks whether an unresolved theme feels intentional and generative; its applicability field is generic.

## Candidate interpretation

1. Identify a thematic tension materially developed in the supplied text. An unanswered event or prediction about future plot is not by itself an unresolved theme. An explicit concluding moral does not automatically erase a genuine contradiction developed earlier; equally, a contradiction imagined mainly by the reviewer is not sufficient.
2. Use `NOT_APPLICABLE` when the visible scope has no relevant thematic question left open, including when a thematic position is resolved. This is not a penalty for resolving a theme.
3. Use `CANNOT_ASSESS` when the supplied scope does not allow a defensible assessment of whether a meaningful thematic tension remains or how it functions. In particular, a partial excerpt may not show how the whole work treats that tension.
4. When a relevant tension does remain open and the supplied scope supports evaluation, use `YES` if the text makes the openness feel artistically purposeful and productive of interpretation; use `NO` if it instead feels arbitrary, abandoned or unproductive. Both are interpretive judgments, not claims about an author's private intentions. Give a specific visible reason and evidence; when missing textual or scope evidence prevents the assessment, use `CANNOT_ASSESS`. Ordinary interpretive disagreement alone does not make the supplied evidence unavailable.

This is not a literal rule that every story must have an unresolved theme, a plot cliffhanger, a stated message, or a single correct interpretation. A question can have more than one defensible answer. On this conditional interpretation an attempted open question that the story subsequently closes may be `NOT_APPLICABLE` rather than `NO`; whether that is desirable is itself a prospective design choice. A closed moral and an open plot can coexist; an open ethical conflict and a closed plot can also coexist. Explicitly flag disagreement rather than treating theme detection as a mechanically provable property.

## Illustrative invented controls

These tiny invented examples communicate the intended distinction, not human reference labels or real-story validation:

- A fable resolves a choice and explicitly embraces generosity; a final sentence says tomorrow's weather is unknown. The future weather alone does not make generosity unresolved; `NOT_APPLICABLE` is a plausible answer for this criterion.
- A character saves one neighbor at another's expense; the story gives both relationships weight and closes without resolving whether the choice was just. `YES` is plausible if the unresolved ethical tension remains productive, though alternative readings are possible.
- A story repeatedly raises a conflict about loyalty, drops it without connection to its ending, and offers no meaningful way to understand the omission. `NO` is plausible if the unresolved tension feels abandoned, but this is a subjective reading, not a simple absence test.
- A fragment ends while a thematic conflict has only begun. `CANNOT_ASSESS` may be appropriate for the work's overall thematic handling; the fragment's local effects may still be discussed.

## Evidence and planned comparison

The candidate responds to a verdict-visible review of three convenience-selected PsychDepth development pairs. It has not been tested against independent items, actual new model judgments, nonexpert/expert references or counterbalanced prompts. One reviewer judged one contrast relatively weak, one least secure, and one more plausible but contestable. The reviewer also cautioned against requiring an explicit resolved position for inapplicability, treating a final moral as automatically resolving earlier tensions, and using `CANNOT_ASSESS` for ordinary interpretive disagreement. The candidate accounts for those concerns, without making the distinction objective. The same stories and prior outcomes informed the proposal, so any replay on them is development analysis, not confirmation.

A useful next comparison would use the same frozen texts and model/settings across original versus candidate instructions, reverse or randomize presentation order, retain all four verdict states and exact source evidence, then review disagreements without access to original arm identity where feasible. Evaluate both false forced applicability and inappropriate `CANNOT_ASSESS`, along with agreement and coverage; do not trade one for the other silently. Preserve single-draft versus whole-work scope and measure added prompt cost. User-authorized serial collection and no-resend rules apply; this document sends and schedules no requests. The minimal acceptance is an actual bounded judged comparison when the active collection lane is available; synthetic examples alone cannot establish improvement.
