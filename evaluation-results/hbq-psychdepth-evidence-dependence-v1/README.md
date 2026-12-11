# Quotation reuse in a PsychDepth development snapshot

We examined the saved evidence for 9,078 verdicts across 51 previously analyzed short stories. The banks contain 11,685 exact-quotation items: 11,427 occur in the associated story and 258 occur only in its supplied context. None was absent from both. This is a literal occurrence check, not evidence that a quote supports its verdict. Summary-only evidence was not assessed.

Within each story, those quotation items contain 3,473 distinct exact strings. Of these, 2,021 were attached to more than one criterion, including 1,643 attached to criteria in at least two positive scoring domains. Every one of the 51 stories had some cross-domain reuse. Most reused strings were more than short fragments: 1,838 had at least eight whitespace-delimited words. The most widely shared string appeared with 32 criteria across eight positive domains; it was 12 words long.

This is a selected, previously exposed development cohort; stories and premises recur. A passage can legitimately support multiple criteria, and identical wording is not proof of redundant reasoning, an incorrect verdict, or inflated scores. Conversely, several leaf citations do not automatically constitute independent evidence. The count groups exact strings within a story, so it misses overlaps and paraphrases. Literal presence does not establish relevance, entailment, original model identity, human alignment, or release readiness. No model call or new human label was used.

The [aggregate](summary.json) omits prose, quotations, individual verdicts and reader ratings. With the retained private aggregates, `project_summary.py REUSE DOMAINS OUTPUT` reproduces it; the public summary alone cannot reconstruct or authenticate the original verdicts. The [previous cohort analysis](../hbq-psychdepth-reader-alignment-v1/README.md) describes the comparison and its independent limitations.

## One shared quotation, three uses

We reviewed three criteria from the single story containing the most-shared quotation; this example was selected for maximum reuse, not as a representative case. One saved YES judgment used the sentence to support character agency, a NO judgment compared it with the following paragraph when assessing repetition, and a YES judgment cited it alongside other passages when interpreting the ending. The notes make distinct arguments; the latter two supply additional quotations. The agency decision is plausible, though the practical consequences of the action are not shown, and the ending's adequacy remains open to interpretation.

This is one analyst's reading of three of the 32 criteria, not a correctness finding for the remaining uses, an independent model vote, human validation or a population estimate. The saved compiled question payload, supplied source and the selected verdict bindings were checked; no prose or individual verdict text is reproduced here.

## A scorer-only sensitivity for that example

Four of the 32 judgments cited the shared sentence as their only evidence item; all four were YES. As a deliberately hypothetical check, we marked those four judgments unassessed in memory and held all other saved judgments fixed. The observed score changed from 53.8668 to 53.0631, and the guarded grouped-completion range widened from 53.2591–54.1382 to 49.5257–54.1382. The latter range describes scorer completions, not a confidence interval.

The passage and notes remain available, and the other 28 judgments citing it remain unchanged. Sole citation does not prove a judgment unsupported; the four hypothetical changes are not new evaluations, a recommended correction, or evidence that the score is wrong. This outcome-selected, single-story sensitivity does not establish the effect in other work or human alignment. The original verdicts and score were preserved.
