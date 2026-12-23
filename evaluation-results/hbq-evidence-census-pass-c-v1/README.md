# Evidence census C: retained LAMP Batch-3/5

## Did repeated rankings agree with professional writers?

On ten shared within-group comparisons, both historical judges scored
**.50 on the repeat** against the three assessors' majority. R391 is a
five-module profile selected on opened labels. These four groups are
development data, not a test of canonical CWR or fresh confirmation.

| Historical judge | First → repeat credit | Correct twice / wrong twice | Reversed / one tie / both tied | Mean absolute change (0–100) | Original baseline / scene variant, first only |
|---|---:|---:|---:|---:|---:|
| Grok | .55 → .50 | 5 / 4 | 0 / 1 / 0 | 3.42 | .55 / .60 |
| Sol | .60 → .50 | 4 / 3 | 3 / 0 / 0 | 5.41 | .70 / .70 |

All methods in the table use the same ten pairs. A model tie receives
half credit against a strict majority. Of 12 passages in four triplets,
11 have scores on both passes for both judges. Neither judge hit an exact
or near endpoint (outer tenth) in its 22 matched R391 scores. The two
judges never gave opposing strict orders on the first pass (one pair had
a tie), but opposed each other on four repeat pairs. This between-judge
comparison is distinct from the within-judge reversals above.

The four groups contribute three, three, three and one shared pairs.
Dropping one group at a time gives repeat credit ranges .429–.571 for
Grok and .286–.571 for Sol, not confidence intervals. One unadmitted
Sol packet left 39/47 answers for a passage; its two comparisons are
missing, not ties. Across all 12 available Grok pairs, five orders
were correct twice, five wrong twice, one reversed and one changed tie
state. The original baseline and scene repeat summaries use different
coverage by judge; the retained aggregate does not give their matched
repeat human credits. None of this supports promoting R391.

[Aggregate](matched-preference.json) · [Reproducer](matched_preference.py).
Run `python -B matched_preference.py LAMP_ROOT` on the retained study
directory. Five pinned historical files bind selected passages, repeat
identities, the prior repeat summary, R391 scores, original predictions
and previously opened majority decisions. An independent recount from
the three assessor orders reproduced both judges' counts. No new labels,
provider calls, native admission or repair are involved.

## Census scope and reproduction

This provider-free projection reads only the descriptor's retained plans, source artifacts, collection roots, receipts and code bytes. Historical collectors and admission readers are never imported or executed. It adds the main Batch-3/5 native leaf joins and the separately identified planned-repeat joins to the partial census begun in passes A and B. Earlier LAMP collections remain unresolved.

The main denominator is 522 planned requests per endpoint and 8,107 observed accepted leaves. Planned repeats have 72 requests per endpoint and 1,120 observed leaves, which are not extra human-alignment votes. Preserve all 29 source groups, including the separately retained 25 admitted and four excluded groups. Only two excluded groups have unadmitted requests; two retain complete request leaves but fail the historical score/admission criteria, which this census does not recompute. The 1,188 client sessions include 1,178 accepted native identities, two unadmitted Sol native identities, and eight Grok slots classified definitely not contacted.

Sol main 57 keeps its original controller failure and its independently pinned local schema repair. Main 68 and repeat 21 stay unknown-exit, unadmitted and no-resend. Planned-repeat IDs and original ordinals remain distinct even when prompt or source bytes are identical. Accepted leaves preserve request and question order. The adapter fails on missing or mismatched pins, overlapping ordinal lineages, wrong native identities, altered leaf order, or changed intent, contact, terminal or repeat-parent bindings.

Run from the repository with its Python environment:

```powershell
.\.venv\Scripts\python.exe -B evaluation-results/hbq-evidence-census-pass-c-v1/census.py --control-root <private-control-root> --output-root <fresh-private-descendant> --dry-run
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_evidence_census_pass_c.py
```

The dry run validates the complete projection and prints canonical JSON-object digests without writing output. Omitting `--dry-run` creates a fresh output directory outside the repository and retained LAMP tree; existing output is never overwritten. `census.json` contains aggregates, hashes and allowlisted source locators. `private-slots.json` remains task-local and contains hashed slot/source/native identities, ordered leaf identities and verdicts, original repeat ordinals and planned-repeat IDs, and immutable lineage commitments. Neither export includes prose, rater IDs, raw native UUIDs or absolute input paths. No public observed summary is generated here.

This remains a partial census. Retained contact admissions are local controller evidence, not a physical-contact count. Grok broker receipts commit native envelope hashes without materializing those envelopes here. Historical Sol requested settings do not establish native model/effort attestation. Plan and collection runner hashes are retained separately rather than treated as an identical full execution contract. Source bytes are read only for their hashes; unused preferences, rankings and rationales are not projected.
