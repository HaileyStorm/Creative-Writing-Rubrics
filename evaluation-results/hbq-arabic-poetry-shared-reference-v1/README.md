# Arabic poetry: methods on reader-concordant pairs

This post-hoc companion to the [stopped-prefix report](../hbq-arabic-poetry-stopped-prefix-v1/README.md) and [reader-agreement analysis](../hbq-arabic-poetry-stopped-reader-agreement-v1/README.md) compares both methods on exactly the same pairs where both existing readers gave strict ratings in the same direction. The completed prefix has ten poems in two prompt groups. Each completed group contains five source systems; 15 of 25 planned cases remain incomplete after the original run timed out.

| Existing reader axis | Reader-concordant strict pairs | Both CWR and direct comparator matched | CWR matched, comparator tied | CWR pair credit | Comparator pair credit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Overall | 17 | 14 | 3 | 1.000 | 0.912 |
| Quality | 14 | 12 | 2 | 1.000 | 0.929 |

Pair credit is one for matching the shared reader direction, half for a model tie and zero for the opposite direction. These are pooled completed-pair credits; both groups contribute. The comparator uses a seven-point integer scale, whereas CWR has a more granular 0–100 scale, so ties are not directly comparable evidence of accuracy. The comparator asks about aesthetic appeal, while the source reader axes are overall and poetic quality; construct equivalence is not established.

The reader-concordant subsets exclude the other 3 of 20 completed pairs on overall and 6 on quality, where a reader tied or the readers disagreed. A further 30 of the 50 planned within-prompt pairs are missing because cases did not complete. This subset was chosen after seeing the earlier development analyses; pairs share poems, prompts, systems and readers. Source reader labels do not independently prove distinct people or the exact text and interface they saw. These findings do not establish general superiority, an independent human ceiling, a causal effect or candidate promotion.

## Reproduction

`stopped_prefix_shared_reference_v1.py --root <private-pilot-root> --output <new-output.json>` binds the original plan, held record, two source reader files, prior agreement aggregate and saved completed score/verdict/comparator records. It independently recomputes the previous reader-agreement dispositions before constructing a paired method-outcome matrix for the concordant subset. It reads the saved source rows and model outputs locally, but emits no individual poems, ratings, rationales or scores. Those source records and the earlier agreement aggregate remain private reproduction inputs; hashes alone do not authenticate original provider execution, reader presentation or remote settlement.

Input plan SHA-256 `093a9d99febbdf334b7c6c9e06866458dd2d195eb7006a3483cd54cb17a3f9c1`; held record `6e7231b371d64b627fc05bbd0339f24a7567f122c24d4b6d7ffee92501446bf3`; reader-agreement aggregate `b030dce5436f1bb5a9bbca6ae005b28525fe5714b6ca526d5a94ae1df8513d48`; this aggregate `b59651fd5db3e3426a071c15f66a3c798929a6e843f00e2ec248e3167343b775`. No new judgments, human labels, provider calls or request retries were made.
