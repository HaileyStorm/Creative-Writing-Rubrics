# Italian metaphor development screen: direct vs linked interpretation

This is a post-baseline development study, not an independent confirmation.
Use only the 22 development targets in [the frozen split](manifest.json).
Neither the 43 reserves nor reader ratings enter any judgment. The target
is meaningfulness of the expression, not beauty, literary effectiveness
or canonical CWR. Familiarity with the published source cannot be excluded.

For each expression, present it alone or with the original Italian introduction
and passage. Separate fresh sessions see one condition, one method and one
item only. Do not include author or title metadata. The [Italian prompts](design.py)
give direct judgment a 1–5 scale. The experimental diagnostic scores 1 plus
one point each for a coherent reading, specific relation, supporting cue
and substantive inference. Keep all four answers, even if inconsistent.
A brief rationale is required in either arm. No human annotation, tools,
retrieval, training, repairs or automatic retries.

Two passes of 22 × 2 conditions × 2 methods = 176 planned independent
sessions, GPT-6.1 Sol high on the current ChatGPT account only, ordered
by prompt SHA-256 within each pass. This repeats the same order and
does not estimate an order or between-judge effect. Require complete
verified native sessions with distinct IDs and unchanged prompts before
analysis. A stop or invalid result holds the run; retain all attempts.

Primary comparison: predict the change in reader mean (context minus
alone) by the change in model score. Use the original 227 strict pairs,
half credit for ties. Report each pass and the paired difference in
net stable credit (right twice minus wrong twice over 227), keeping
reversals and ties distinct. Report change MAE, condition-level agreement
with reader rankings, floor/ceiling, drift and coverage. Compare the
fixed lexical controls separately. Use the original 4,000 paired author
resamples, seed 105634; no independent-reader uncertainty is available.

Consider a future replication only if the diagnostic beats direct in
both passes on change ranking, has a positive net stable difference
with its lower percentile above zero, and does not increase mean change
MAE across passes. No reserve release or default change follows automatically.
For interpretation, inspect how often individual answers change and which
distinctions collapse at the score endpoints. Publish aggregates only.

Run `python -B design.py FILE.xlsx` to print the commitment over schema,
ordered input and prompt hashes, instructions and protocol. This command
neither contacts a provider nor reads numeric ratings.
