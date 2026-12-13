# Declare the scope of a sectioned story

Headings inside a work do not necessarily make the requested evaluation a multi-chapter sequence. This invented example declares that the entire supplied artifact is one complete standalone story and that no external character sheet or previous installment was supplied. The contract describes the evaluation task; it does not prescribe a verdict.

From this directory, render the existing canonical long-range repetition question with the task context:

```bash
cwr render-judge --bundle prose.short_story --artifact story.txt \
  --artifact-id invented-sectioned-story --task-contract contract.json \
  --question-id penalty.repetition.long_range
```

To inspect character continuity instead, replace the question ID with `craft.narrative.characterization.canon`. To preview both leaves in one prompt, replace the single selection with `--question-ids` followed by both IDs. The plural option renders the selected leaves in bundle order, just as a judge run does, and rejects unknown IDs. The existing singular option retains its single-value behavior. A preview of selected leaves represents one batch only if the real run uses those same leaves together with matching inputs and rendering settings.

The bundle accepts `prose_fiction` at `story` scope. The renderer supplies the declared context in a delimited evaluation-data block, alongside the original question wording and applicability conditions. The empty goals and requirements add no task-specific scoring questions or gates. An actual judge must still determine applicability from the artifact, request and evidence: a declaration does not force `NOT_APPLICABLE`, prove character consistency, or settle the interpretation of “prior behavior.” A multi-chapter manuscript or excerpt needs its own accurate scope and an appropriate bundle; do not relabel one merely to match this example.

Supplying a contract changes the judging context. Use it for a newly configured run, not to change the meaning of an existing checkpoint or reuse an earlier model request. This example is invented and demonstrates rendering only; it is not a human label, a model judgment, or evidence of improved agreement.
