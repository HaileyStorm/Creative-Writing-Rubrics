# Did editors preferentially retain the proposed wording?

The [blind comparison](README.md) called voice preserved on all 96
assessments. Both feedback methods were told about the original
generator's proposed preservation anchors. Judges were not given
this metadata. Check whether anchor wording survived more often than
other text of the same length in the same draft. This is a lexical
diagnostic, not a new assessment of voice or meaning.

Use the 12 published development drafts only. The eight story and
poem roots form the clean comparison; keep all four excerpt pairs
separate because of the generic batch exception. No held-back texts,
new judgments or outcome-based selection. After checking original
coverage and before measuring edited retention, fix these definitions:

* Case-fold, then take Unicode word runs. Each of the 44 quotes is a
  unique contiguous word sequence in its original. Count it as retained
  if the same sequence occurs anywhere in the revision. Also report
  literal substring counts including case and punctuation.
* For each quote, take every same-length window in the original that
  touches no anchor word. Count starts, not unique strings. All quotes
  have at least 76 controls. Measure the fraction found in each edit.
  Overlapping windows are dependent and need not be complete clauses.
* Subtract this fraction from the anchor's 0/1 retention, average within
  draft, then average drafts equally. Report raw, control and adjusted
  rates by arm and paired CWR minus generic changes with leave-one-draft
  ranges. Count discordant anchor pairs.
* At the edit level, cross all anchors retained versus any changed with
  the existing four blind readings: voice kept throughout, any new defect
  flagged and consistently useful (better, voice kept and no defect in
  all four). No inference about the cause of a defect or who wrote better.

This post-result comparison cannot authenticate author intent or decide
whether a paraphrase helped. No candidate or confirmation decision.
