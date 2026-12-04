# Prospective poetry observation/function pilot

**Preparation only: no results, human labels, provider qualification or grading
activation.** This package freezes a small synthetic diagnostic and its mechanical
response checks. It establishes no effect, human alignment, clinical provenance,
literary ground truth or rubric promotion.

Four new AI-authored families each have two line-break presentations. Ordered
words and punctuation stay identical within each pair; two families supply
quietness and ambiguity controls. These texts were generated for this project
under its instruction permitting AI-written controlled variants. They were not
taken from human research participants, patient records, private original poems
or an external text corpus. No claim about a real person's condition is made.

The frozen design plans 32 judging responses: eight texts, two instruction arms
and two registered repeats. Each asks the unchanged sound, rhythm and lineation
questions, yielding 48 leaf slots per arm. Exact prompts, response schema,
counterbalanced order and prospective analysis are included. Planned repeats
are distinct samples; they are not retries. Literal future settings are
gpt-6.1-sol/high, tools off, serial concurrency one and cwr_no_retry.

## Proposed comparison and limits

The question-only pilot baseline and the treatment share the same native leaf
questions and response schema. The treatment appends an instruction separating
observable recurrence or presentation from a source-supported functional reading.
The baseline is not the complete canonical production prompt. Extra instruction
can change attention or diligence, so even a positive screen would concern the
whole prompt package, not a unique causal effect of separation.

The reviewed contract requires assessment of every substantive functional claim,
with any unsupported claim making its slot unsupported. Positive findings require
matched-slot supported replacements; silence, generic hedging or unchanged YES
without functional support is not success. Missing and unresolved observations
retain the fixed denominators. Quietness, ambiguity and uncertainty are not
automatically defects, and no artistic effect or gold aesthetic verdict is forced.
No score, weight, activation rule or canonical default is changed.

See [the exact reviewed contract](pilot/CONTRACT.md). Its references to earlier
local worklog entries explain the hypothesis; those private notes and prior
research material are not included or independently established by this package.
The contract's reference to no original poem text means no earlier research poem;
the new AI-authored diagnostic texts are supplied here.

## Contents and invented checks

- `pilot/stimuli.json`: eight new AI-authored presentations and declared hypotheses.
- `pilot/plan.json`: exact 32-position prompts, identities, order and byte hashes.
- `pilot/response-schema.json`: identical response shape for both arms.
- `pilot/CONTRACT.md`, `pilot/prepare.py`, `pilot/MANIFEST.json`: unchanged reviewed
  revision-02 contract, deterministic preparation source and commitments.
- `validate_response.py`, `test_acceptance.py`: reviewed provider-free response
  validator and composed invented acceptance check.

From this directory:

```text
python -B test_acceptance.py --pilot ./pilot
```

Only Python's standard library is needed. The check invents responses; it does
not grade the texts or call a provider. It covers the four native verdict states,
missing responses, malformed/unknown shapes, excessive nesting, forged binding
metadata and exact quotation evidence. All matching locations of a repeated
quote remain visible. Invalid evidence does not rewrite a verdict. Mechanical
shape/quotation validity does not establish artistic function or claim truth.

Preparation source validates its questions against the pinned public registry
before creating new files. Its source is available at
[CWR revision ca546f3](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/ca546f356f289380096db5301fc23fd0ea9e03fe/registry/all_modules.json),
SHA256 `ea3a62183cae49b9d56f2254ed852d8139de369e38101a17f7fc31e8e0bba206`.
To regenerate, copy `prepare.py` and `CONTRACT.md` into a fresh directory and
pass the absolute path of that exact registry to `python -B prepare.py --registry`.
Existing frozen outputs are refused; do not overwrite this snapshot.

## Future use

No native/backend structured-output acceptance, collection account, effective
generation settings, runtime tools inventory or capacity is qualified here.
This package implements no dispatcher. Future grading requires its separate
authorized owner integration and the contract's stop/no-resend rules. Any
successful synthetic screen would still require a separately frozen appropriate
human-reference study before an expert/nonexpert alignment or promotion claim.

The superseded v1 draft remains separately retained outside this public package.
`PUBLICATION_MANIFEST.json` binds the complete prospective payload. No actual
model results, private source locations, historical requests, clinical records,
human target values or native receipts are included.
