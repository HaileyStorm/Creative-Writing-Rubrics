# Poetry function-evidence pilot: local synthetic result

The tested instruction package did not demonstrate the prespecified reduction
in unsupported functional assertions. This is a small synthetic diagnostic,
not evidence of human alignment or grounds for changing the production rubric.

## Design and execution

The [frozen contract](pilot/CONTRACT.md) specifies four AI-authored poem families,
two line-break variants, two instruction arms and two planned repeats: 32
responses and 48 leaf slots per arm. The baseline uses the pilot's question-only
instruction, not the complete canonical production prompt. The candidate adds an
instruction separating observable devices from interpretations of their function.
Because the candidate instruction is longer, any difference could also reflect
attention or diligence. The poems and prompts were frozen before these outputs.

All 32 responses completed using the project's recorded Sol/high, tools-off
collection path. Local replay of saved native receipts, response shapes and
exact structured evidence quotations passed for all 32. Those checks do not
establish semantic correctness, a complete enabled-tool inventory, or provider
settlement. No human ratings were used.

Eight agents reviewed separately masked packets against the supplied poems;
packets omitted explicit arm and counterpart labels, although response wording
could reveal the condition. Each packet was reviewed by one agent; these are
fallible model judgments, not independent human labels. Each question's
substantive functional claims were examined and uncertain claims retained.

## Fixed-denominator findings

| Finding | Baseline | Candidate |
| --- | ---: | ---: |
| Planned and reviewed leaf slots | 48 | 48 |
| Slots with an unsupported claim | 0 | 0 |
| Slots with no unsupported claim but an unresolved claim | 0 | 3 |
| YES | 47 | 45 |
| CANNOT_ASSESS | 1 | 3 |

Treating the three unresolved slots conservatively, the candidate-minus-baseline
unsupported-slot count ranges from 0 to 3. Thus the candidate cannot have fewer
unsupported slots on these reviews. The prespecified criterion also requires
matched supported replacements; none has been established, and no improvement
claim is made. All structured evidence-quotation sets were judged exact. This
count does not cover quotation-like text embedded in explanations, where one
reviewer noted capitalization and punctuation differences.

Every family and repeat had zero definitely unsupported slots in both arms.
The three candidate unknowns occurred in family 02 in each repeat and family 04
in repeat 2; the baseline had none. Each family/repeat cell has six slots per
arm. Reviewers marked all four specified semantic flags absent in all 96 slots.
These flag findings and the per-slot categories are reviewer interpretations,
not independently verified facts.

In the 48 matched baseline-to-candidate slots, 45 were YES in both arms,
two changed from YES to CANNOT_ASSESS, and one was CANNOT_ASSESS in both.
Across the 24 matched repeat pairs per arm, state agreement was 23/24 in each
arm. Across the 24 line-break-variant pairs per arm, state agreement was 23/24
for the baseline and 21/24 for the candidate. These are descriptive state
comparisons: the same four poem families recur, the line-break intervention can
legitimately affect reading, and a matching state does not establish matching
explanations or correctness. No confidence interval or independent-trials
interpretation follows.

Three further agents independently examined the unresolved sound slots without
the original reviews or arm mapping. Each identified an actual repeated sound
and a plausible, qualified functional reading; none identified a definite
unsupported assertion. They retained uncertainty about purposeful effect. These
follow-up opinions do not establish author intent, change the original review
classifications or narrow the stated bounds.

## Interpretation and reproduction limits

The study varies presentation and instruction within a small, deliberately
constructed set; repeat outputs and question leaves are not independent poems.
The reviews are interpretive, not ground truth, and the extra instruction changes
more than one thing. The finding is limited to this question-only setting and
does not rule out other changes or results on literary texts with human reference
data. The canonical baseline and candidate rubric remain unpromoted.

The frozen public plan, stimuli, schema and response validator are in this
directory. The aggregate summary of masked reviews has SHA-256
`5814bf6427b117739d0897f49a8532c23be00fc433b38b06c859bcb4e35498cf`;
the local receipt/quotation verification has SHA-256
`ec3a8be8f717f468fdb436c97f45ab3c08fc2b26cce712d4252558b5fd1a1d3e`.
The local state cross-tab has SHA-256
`9d99a66e40fdd6bbb243f9b57c85241b910b5aa18dfed0eba9e8ca9fd0419778`.
The actual responses, per-claim reviews and native receipts remain local; these
hashes are commitments, not a public reproduction package or independent proof
of the reported judgments.
