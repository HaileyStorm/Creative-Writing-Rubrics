# Actor knowledge before action: synthetic R4 screen

Both methods correctly classified actor knowledge on **12/12** passages. The direct judge also cited a complete prespecified evidence set on **7/12**; the explicit tracing judge did so on **8/12**. The tracing method **failed the advancement screen**: it needed 10/12 and at least 2 more grounded answers than direct. It gained 1. No premature or indeterminate case passed the grounded rule only under direct, so the no-loss condition was met.

The task asked whether a specified character could know a supplied fact by a specified action. Both arms received the same eight numbered sentences and focal question. They answered `supported`, `premature` or `indeterminate` and cited two to four distinct sentence IDs. The tracing prompt added a short procedure for following story time and access through observation, communication or inference. Neither arm had to discover which fact to check. The result does not compare the production CWR leaf’s native outputs or change that rubric.

| Authored status | Cases | Direct: correct status plus evidence | Tracing: correct status plus evidence |
| --- | ---: | ---: | ---: |
| Supported | 4 | 3 | 3 |
| Premature | 4 | 3 | 3 |
| Indeterminate | 4 | 1 | 2 |

The evidence check asks whether the cited IDs contain every member of one preselected decisive set; it permits extra IDs within the cap. It does not require exact equality to that set, and it does not verify that cited sentences semantically justify the answer or reveal the judge’s reasoning. Both methods passed this combined check on 6 cases, tracing alone on 2, direct alone on 1, and neither on 3.

The original joined run replayed all 24/24 saved native receipts. Both methods used the same pinned augmented home-instruction condition and the same requested Sol/high, tools-disabled serial setup. Native fields such as time and working directory could vary. This was not neutral instruction isolation. The first arm was balanced within each status before grading; balance is not randomization or proof that order had no effect.

These are four dependent, project-authored triads: routing, flashback, inference and focalization. Variants within each family share almost all their wording and the same focal action. Blind model review prompted revisions before grading. The inference triad was revised to separate narrator access from character access and close an unintended earlier observation route; the final R4 timing clarification followed that review and was not a fresh independent review. This is a constructed diagnostic, not human validation, a general reliability estimate, or evidence of literary quality. No statistical interval or promotion follows.

[Public aggregate](aggregate.json) · [Reproducer](reproduce.py). The files publish no excerpts, item-level responses, or key. Verify the public files byte for byte from the retained study directory with `python reproduce.py --study-root <retained-directory> --check`. This checks the public projection and arithmetic without reading private case files or replaying provider evidence.
