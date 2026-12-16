# Refrain function: synthetic economy-module follow-up

The existing seven-question CWR economy module gave a higher score to the intended functional-refrain variant in **one of three** newly constructed pairs, and tied the other two. Five of the six scores were 100/100; all six reports were scored and reported complete coverage. This follow-up tests sensitivity on selected examples, not whether the module aligns with readers or whether any passage is objectively better.

The three AI-authored pairs each repeat a short phrase. One version was intended to change its narrative function or consequence as the scene progresses; its counterpart repeats the same event. An independent agent reviewed the six passages under opaque IDs before the model calls and classified all six in the intended categories. It also noted that the static repetitions could convey suspense, insistence or a deliberately stalled procedure. That review is not a human label and does not settle artistic value or intention.

| Pair | Intended functional score | Intended static score | Result |
| --- | ---: | ---: | --- |
| A | 100 | 100 | Tie |
| B | 100 | 21.0526 | Functional variant higher |
| C | 100 | 100 | Tie |

In pair B, four verdicts changed from NO on the static variant to YES on the functional variant: `earns_place`, `no_restatement`, `functional_repetition`, and `length_fit`. The other two pairs had no changed economy verdict. These verdict transitions describe the saved model outputs; they do not prove why the model judged them or that the judgments are wrong.

The lower repeated-four-word-window fraction favored the intended functional version in all three pairs, but the static variants repeat substantial surrounding wording as well as the phrase, so this is an obvious lexical contrast rather than an isolated test of meaning. The functional variants were also shorter by one to five regex-counted words. A lexical rule would risk penalizing meaningful refrain; neither a model score nor word count is a general quality measure.

This study was chosen after the earlier [three-pair economy diagnostic](../hbq-refrain-economy-diagnostic-20261216/README.md), which favored the intended progress variant twice and tied once. The examples, dimensions and selection are dependent and synthetic; repeated ceiling scores and the present two ties do not establish human disagreement, a causal failure, general reliability or a reason to promote a rubric change. No human reference or third-party text was used.

## Execution and reproduction

The six distinct prompts used the unchanged seven-question module on the current-account Sol/high serial lane with tools disabled and no automatic resend. The original local session reported a successful six-case join; all six native receipts were replayed before analysis. That establishes the retained local execution and replay, not independently authenticated backend identity or physical send count.

The [aggregate](aggregate.json) contains the synthetic pair outcomes and lexical controls without passages or model explanations. `project_public.py PRIVATE_AGGREGATE NEW_OUTPUT` checks the retained private aggregate hash and regenerates the public JSON; it does not itself replay the six model receipts. The prior study, its full inputs and original results remain separate. No provider calls are needed for the projection.
