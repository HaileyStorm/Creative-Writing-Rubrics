# Synthetic revision utility: matched critique pilot

This exploratory pilot compares revisions guided by existing CWR economy observations with revisions guided by strong generic critique. It uses four short, AI-authored passages deliberately selected after the [earlier repetition diagnostic](../hbq-refrain-confound-20261216/README.md); it is not a natural-text sample, a human-rated study, or independent confirmation. Stable repetition can be effective; the earlier intended labels are not human judgments.

For each passage, one critic received the seven saved economy criteria, verdicts, notes and evidence, while a generic critic received the same passage and task without those observations. Both were asked for up to three grounded, useful suggestions, or to recommend no change. Separate editors received the same original, a common editing instruction and one critique, without arm names or rubric identifiers. All critiques, revisions and blinded comparisons used separate current-account Sol/high, tools-disabled calls; this does not establish equal internal compute or an independent judge model. The CWR-informed and generic feedback had median lengths of 83.5 and 83 words (ranges 74–87 and 68–96), respectively.

All eight critiques and all eight revisions completed and their native receipts were replayed before comparison. Two pairs of revisions were **byte-identical to each other and to the original**. The other two pairs were compared by a blinded judge in both presentation orders, using only the original and revisions, with no feedback or arm identity.

| Outcome across four source passages | Cases |
| --- | ---: |
| Identical revisions, deterministic tie | 2 |
| Generic-guided revision preferred in both orders | 1 |
| Order-dependent choice | 1 |
| CWR-guided revision preferred in both orders | 0 |

Across the four model comparisons on the two distinct pairs, the judge selected the CWR-informed revision once and the generic revision three times; it selected the first-displayed text three times. These are four dependent comparisons of two pairs, not four independent cases. The CWR-informed editor left 3/4 originals byte-identical, versus 2/4 for generic. Median case-sensitive whitespace-token edit distance divided by original length was 0 for the CWR-informed arm and 0.0182 for generic. This measures change magnitude, not quality, preservation or improvement.

The frozen screen required at least three of four sources to favor the CWR-informed revision in both orders and none to favor generic in both orders: **it failed**. After the revision outputs were frozen, but before any pairwise judging, we discovered that two pairs were identical and added the [documented amendment](JUDGMENT-AMENDMENT.md): count those cases as deterministic ties without submitting duplicate prompts, retain them in the denominator, and judge the two distinct pairs in both orders. This made the original threshold impossible regardless of later judgments. The amendment was outcome-informed and the two ties are not model votes. The first local judgment preparation stopped on duplicate prompt hashes before dispatch and was retained.

The model judge was asked to compare the revisions' literary effectiveness and preservation of original facts and voice, **not** to judge an independent human preference. The initial experiment did not separately rate either revision against the original; a later [post-hoc follow-up](original-comparison.md) did so on these same selected synthetic cases. Different critique inputs, same-model self-preference, deliberate source selection, very short texts and order effects limit inference. This result is not evidence that generic critique generally outperforms CWR; it is a negative result for this specific four-case pilot and motivates stronger, independently rated, natural-text revision comparisons.

[Protocol](PROTOCOL.md), [amendment](JUDGMENT-AMENDMENT.md), and [aggregate](aggregate.json) describe the design and full counts. `analyze.py` reconstructs this aggregate from the separately retained private frozen plans, responses and arm map; it requires `--study-dir`, `--judgment-freeze-sha256` and a new `--output`. The local source texts, feedback, individual revisions and judgments remain private. Analyzer replay does not independently authenticate model contact; the original joined sessions and native receipt verification remain in local study evidence.

Prediction-freeze SHA-256 `e52a29d21396737d270cb66489d100734c25f30ef193c9957f6a21aca1abc57c`; editor-freeze SHA-256 `9693e6267c7699bcbd68dc63ad6f567c731486c788baa9f610ce0e8fdd7382fd`; aggregate SHA-256 `5914672e13265b88552da5a7c048e2fc0dcd697707829c5a3d5b7ca1d4824e18`.

## Post-hoc diagnosis of unchanged revisions

A literal, post-hoc coding of the eight saved critiques found five that explicitly began by recommending no change; all five editors returned the original unchanged. Three explicitly suggested one useful change or trim; all three editors changed the text. A separate agent's qualitative review of the saved synthetic cases found that those changes corresponded to the suggested local edits. This is not a blinded human evaluation or evidence that the changes improved the writing. The literal coding and aggregate can be reproduced with `mechanism.py` and the retained private inputs; results are in [mechanism.json](mechanism.json).

Of the three unchanged CWR-informed cases, two had no negative verdicts among the seven prior economy criteria. The other had two negative verdicts, yet the critic advised preserving the repetition as purposeful. The changed CWR-informed case had four negative verdicts; its critic recommended trimming the ending while preserving the refrain. The saved evidence cannot determine whether the critic's override was good editorial judgment or a missed repair. The editors' no-ops here followed the critiques; they do not demonstrate an inability to follow actionable feedback.

A stronger follow-up would specify the desired repair prospectively, include credible no-edit cases, compare each revision with its original, and measure both target resolution and collateral changes. These four selected synthetic passages and post-hoc interpretations cannot establish human preference or a general quality advantage.
