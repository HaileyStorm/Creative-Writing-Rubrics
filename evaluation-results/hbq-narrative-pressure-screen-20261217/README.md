# Narrative-pressure interaction screen: held before scoring

This synthetic development screen compared a direct judgment with a structured cue asking the judge to identify relevant pressures and whether an action links them to a specified outcome. It used six invented development cases in three matched pairs, two arms per case, `gpt-6.1-sol` at `high` effort with tools off on the current account, and a retained 0.165.0 Codex executable. Agent case reviews, not human judgments, supplied the author keys; `Slate-revised` was a post-review replacement for the original ambiguous Slate case and is not an independent replication of that case.

The frozen run allocated eight of twelve planned calls (positions 4908–4915) across four cases. All eight native response receipts verified locally against their prompts and provider records. Seven responses passed the strict JSON and exact-quotation validation and completed three cases; the fourth case's structured response failed response validation because one of its three quotations was not a byte-for-byte substring of the passage (a word-initial letter had been capitalized relative to the source). The runner recorded the failure, stopped immediately, and did not resend or continue.

Because the pre-frozen protocol required a complete twelve-arm run before opening author keys, no author keys were read, no arm map was created, no predictions were frozen, and no score or pass/fail classification exists. The eight allocated positions remain occupied and `automatic_resend` is false. Preserve the original responses, partial allocations and held record locally; the aggregate below contains only counts and hashes.

This is an incomplete synthetic development attempt, not evidence for or against the cue, human alignment, literary quality or internal model reasoning. It does not change any canonical score or rubric.

See [aggregate.json](aggregate.json) for source commitments and allocation hashes. The screen plan, scoring protocol, launcher, receipt freezer and scorer remain under the private study directory because the study did not reach a publishable scoring stage.
