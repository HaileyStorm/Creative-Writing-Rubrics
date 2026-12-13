# Revision feedback across three forms: development comparison

Does a revision guided by a saved rubric critique fare differently from a revision given generic editorial feedback? This small development study gives a mixed answer. Of six two-order overall comparisons, the same-model judge favored the generic revision three times and the CWR-guided revision twice; one comparison changed with presentation order. This is not evidence that either approach is generally better.

## Design

The six inputs were previously AI-generated and judged: two short stories, two poems and two bounded novel passages. They were selected after the investigators saw existing negative criterion verdicts; several had been designed as contrastive defects. For each input, the study generated one revision using broad editorial feedback and one using a saved CWR critique. Both conditions received the same source, original task context and general instruction to preserve the work's defining features. Feedback content differed intentionally, and edit magnitude was not controlled.

After all 12 revisions were frozen, a Sol/high judge compared each pair in both presentation orders without feedback labels. A separate assessment then judged the selected criterion on each revision. All 12 pairwise requests and all 12 criterion-assessment requests completed locally. The pairwise and targeted original command sessions were joined; saved receipts and local terminal records are distinct evidence from provider-side or billing settlement.

## Results

| Two-order disposition | Overall | Voice preservation |
|---|---:|---:|
| Generic revision favored | 3 | 1 |
| CWR-guided revision favored | 2 | 3 |
| Tie | 0 | 2 |
| Order discordant | 1 | 0 |

For the specific criterion selected on each root, both revisions received YES in five pairs; the remaining pair received NO for the generic revision and YES for the CWR-guided revision. These are fresh assessments of the revisions, not controlled changes from a uniformly assessed original. Their meanings differ across the selected criteria.

The comparator reported no introduced defect in either order for all six generic revisions and for five CWR-guided revisions; it reported a defect in both orders for one CWR-guided revision. This is the comparator's assessment under this prompt, not an independently verified defect count.

## Exploratory form breakdown

A post-hoc breakdown gives a different pattern in each form. Of two short stories, both overall comparisons favored the generic revision. Of two poems, both favored the CWR-guided revision. For two novel excerpts, one favored generic and one was order-discordant. The two-condition targeted criterion was YES for both revisions in five roots; the remaining short story was NO for generic and YES for CWR-guided. Each form has only two selected AI-generated examples, and the forms also differ in source and selected criterion. These observations cannot establish a form effect, generalize to a population or validate either judgment method.

`form-sensitivity-v1.json` holds these counts. Run `python form-sensitivity-v1.py PRIVATE_STUDY_DIR` with the original three pinned inputs to reproduce them. Its JSON parser reads the full private records, including prompts and model responses, but emits aggregate states only. It checks the matched source identity and reconciles the overall counts with the saved study summary; it does not independently verify native receipts or an original command join.

## Interpretation and reproducibility

This is a selected, six-root development exercise involving AI-generated writing and same-model judging. Reused contexts and feedback conditions are not independent human observations. The judge saw both versions but not their feedback labels; presentation-order disagreement is retained rather than turned into a tie. Differences in feedback specificity, content and resulting edit magnitude prevent a clean causal attribution. The targeted assessments are not full rubric scores, and no human preferences or references were used. These findings do not establish generalization, a rubric improvement or promotion of a candidate.

The aggregate files omit source passages, revisions, individual answers and rationales. The pairwise recount rechecks the saved comparison plan, terminal, response bindings and native receipts before projecting aggregate dispositions; the targeted recount rechecks the saved targeted plan, terminal, case bindings and verdict hashes. They require the private retained study directory; the pairwise recount also requires the matching source runtime. The targeted recount does not independently replay native receipts. Neither recount proves the original command join or exact physical transmission count.

With the retained inputs and matching runtime, run the pairwise recount with --data-root PRIVATE_STUDY_DIR, --repo MATCHING_CWR_RUNTIME, --plan-sha256 37b552a2245f6f14ab61cd85a31ff9eda96144f68c6ecd7a88f635b6064f02a8 and --terminal-sha256 1fb6936adfdba8d1b8414bce23f05100fb43cffad282f4312be4fa2cd30f8532. Run the targeted recount with the same data-root, --plan-sha256 1563b40a780fc2e1f3ab478b84af6b62c88c187fc7e4d015b95527670ea60689 and --terminal-sha256 d4cb11b612e2fb33bcc6d3a08d601830caeed990840eb8f46c47258029c8c6d2.

The result files record the planned and completed logical assessment requests. They do not claim a one-to-one count of physical transmissions.

## Post-hoc edit magnitude

Relative to the frozen originals, CWR-guided revisions had a smaller case-sensitive whitespace-token Levenshtein distance than generic-feedback revisions in five of six roots; the sixth had equal distances but distinct revision texts. The median distance divided by original token count was **0.0268** for CWR-guided revisions and **0.1129** for generic revisions. This ratio can exceed one and is not the percentage of words replaced. Punctuation stays attached to tokens, and changes to whitespace or line breaks alone do not count.

In the five roots with fewer CWR-guided edits, the saved judge favored CWR-guided voice preservation in three and tied in two. Overall preference favored each condition twice and was order-discordant once. In the equal-distance root, the saved judge favored the generic revision on both dimensions. These are joint descriptions of six selected AI-generated roots and the same-model judgments, not evidence that edit magnitude caused the preference or preserved semantic content. The two versions also differ in feedback and other uncontrolled ways.

`edit-distance-v1.json` records aggregate counts. `python edit_distance.py PRIVATE_STUDY_DIR NEW_OUTPUT.json` reproduces them from the pinned private plan, original/revision freeze and comparison records; the script also reads and verifies the source files named by the freeze. It emits no prose or case IDs. It does not replay provider receipts or establish human judgment, population effects or a candidate improvement.
## Blinded agent review of the saved revisions

Two additional agents each reviewed one short narrative, one poem and one novel excerpt, seeing the original and anonymously ordered revisions without feedback-condition labels or the earlier model judgments. Each assessed voice and overall effectiveness and noted possible introduced problems. Across the six cases, reviewers preferred the CWR-guided version for voice in four and the generic version in two; for overall effectiveness they preferred CWR-guided in two and generic in four. They flagged a possible causal gap in one CWR-guided revision; that assessment is not an adjudicated error. The other five were not flagged for an introduced material contradiction or loss, though reviewers noted aesthetic tradeoffs.

Compared with the earlier two-order judge, the blinded reviews agreed on four of five decisive overall preferences, differed on one, and gave a preference where the earlier result was order-discordant. For voice they agreed on all four decisive earlier preferences and chose a side in two earlier ties. This is a small, selected synthetic sample; the reviewers saw different instructions and had no independent human reference. The responses were transcribed locally rather than preserved as signed agent transcripts. Agreement does not establish correctness, causal benefit or generalization.

`blind-review-v1.json` contains aggregate counts and input commitments. `python blind_review_recount.py PRIVATE_REVIEW_DIR PRIVATE_STUDY_DIR NEW_OUTPUT.json` reproduces the counts from the pinned private blinded packets, mapping, transcribed responses and saved prior comparison. The packets and individual responses include private creative text and are not distributed. The recount verifies these local bindings; it does not authenticate model backend or human review.
A second agent, which had reviewed the other three cases and had not seen the first review or feedback labels, subsequently inspected the flagged case for physical and causal continuity. It also found an unexplained movement in the CWR-guided revision, while distinguishing that gap from a definite contradiction: an unstated cause is possible. It found no comparably material new continuity issue in the other revision. The follow-up was selected because the first review flagged the case, so it is corroboration of one interpretation, not an independent sample or an error-rate estimate. Its local response was summarized rather than preserved as a signed transcript; the creative text remains private.