# Human-written passages: a development comparison

This study assessed 25 source-described human-written passages from five selected prompt groups, with five writers per group. A CWR arm judged four selected leaves, and a separately prompted Sol/high arm rated six dimensions on a half-point 1–5 scale. After the original serial run completed, the predictions were frozen and saved native receipts replayed before the selected existing human reviews were interpreted. No new human labels were created.

Within each prompt group, the analysis compares every passage pair against each recorded reviewer. The same available slots are used for CWR and the direct arm. Agreement receives one point, opposition zero, and a tie by either the reviewer or model one half; each prompt group's credit is averaged equally. These are **not strict-agreement percentages**. On this panel each of the four dimensions had 250 matched pair/reviewer slots across five groups:

| Human dimension and selected CWR leaf | CWR mean credit | Direct mean credit |
| --- | ---: | ---: |
| Grammar / grammar | 0.536 | 0.614 |
| Coherence / causal chain | 0.512 | 0.626 |
| Language use / distinctive voice | 0.434 | 0.540 |
| Engagement / voice pull | 0.488 | 0.538 |

The source's actual premises were not released, so prompt adherence could not be evaluated. CWR leaves and source rating dimensions are related but not equivalent, and the CWR arm is not a full rubric score. Prompt groups, writers and reviewers recur; the 250 slots are dependent observations. The group selection was fixed without inspecting selected ratings, but source previews and published instructions had already exposed some data, with remaining exposure unknown. These are exploratory development results, not population estimates, independent confirmation, a human reliability ceiling or a basis for promoting a candidate.

The aggregate includes state and rating distributions, matched denominators and tie counts. Its secondary source-model section uses the dataset's model labels, not newly authenticated model executions; the source's full model inputs and backend identities were not independently verified. The dataset's overall rating incorporates other dimensions and is not treated as a separate independent criterion. See the [source dataset](https://huggingface.co/datasets/sigma-ai-research/creative_writing) and [review instructions](https://huggingface.co/datasets/sigma-ai-research/creative_writing/blob/10693dc3a0d592312ad91c7b2d98fad18c82a239/review_guidelines.md) for the original task.

No passage text, individual ratings, writer identifiers or prompt-group identifiers are published. To reproduce the aggregate, run `python recount.py <private-study-directory> --freeze-sha256 0068e0159fad863c0ff0defb1c27b861f86f2a6a5b9edb681dbd9e08f53ac8d1`. It requires the private frozen predictions, plan, comparator addendum and pinned source; it parses source records in memory and prints aggregates only. It does not itself establish the original wrapper join, provider identity, source independence or reviewer provenance. The public output suppresses group identifiers and summarizes the original private analysis, SHA-256 `a9e896ceddddab3ba9f372e75febfdce7b6adff1839a2ad39be1f3fdf208527f`.
