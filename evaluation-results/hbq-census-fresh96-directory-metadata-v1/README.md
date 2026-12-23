# Historical fresh96: frozen schedule and output directory membership

This provider-free census binds the historical fresh96 Sol output namespace to
its exact frozen schedule: 64 unique cells, two candidates, 32 items and sixteen
prompt groups. Every scheduled cell's directory name exists exactly once; no
extra directory is accepted. Both candidates cover the same item membership.
This directory-only pass did not locate the collector. Directory membership adds zero
accepted measurements, provider votes or observed leaves and does not establish
request acceptance, output validity, retry cardinality or confirmation eligibility.

`recipe.json` pins the exact Documents-relative freeze and output-root names,
the manifest and raw schedule bytes, candidate and analysis-rule declarations,
and the study/executor source implementations. The executor derives directory
names from sorted compact JSON `{source: cell_id}`, UTF-8, no ASCII escaping,
no NaN, trailing LF, then the first sixteen SHA256 hex characters prefixed
`v10-sol-`. The implementation checks unique cell/candidate/item membership,
stable item-to-prompt-group assignments, transform collisions and exact names.

The four-field manifest binds the declared logical schedule hash. Selective
projection retains only study/hash declarations and cell/candidate/item/group
identifiers. It does not regenerate the full schedule's logical hash. The raw
schedule hash and byte count are independently checked. Both pinned files and
the immediate plain-directory set are rechecked before creating completed output.
Reparse/symlink inputs are rejected. Only top-level directory names are inspected;
directory contents, native receipts, sessions and outcome reports are not opened.

The reused pinned lexical reader decodes the whole schedule as UTF-8 for scanning.
It parses/materializes only selected JSON metadata values; unselected request
payload and human-target values are skipped. This is not a byte or UTF-8 nonaccess
claim. A focused synthetic guard demonstrates that invalid unselected JSON
escapes are not materialized while exact directory mismatches reject. An earlier
invalid-UTF8 test failed before real dataset access; its original bytes are
retained privately and the boundary description was corrected explicitly.

Actual execution completed at 2026-10-07T04:31:40Z, exit zero. Root readback
verified saved geometry, membership and ledger commitments, exact source
snapshots, namespace and limited claims without rereading the real schedule,
opening native output contents or rerunning the census. Public aggregate SHA256:
`511ec660c73b7e85c6c38f251017a091bce28c868c0e8760b02880a810138f30`.
Private ledger SHA256:
`7c8469b89724d86d4a735f9fc9f429c0a5ccc86c9a39d117afa6254adc0bae35`.
Raw logical identifiers remain in the private ledger; aggregate and code are public.

The frozen registry V6 remains unchanged. This evidence has the existing
`nonvoting_output` relationship; it does not replace the `unresolved_locator`
collector edge or increase qualified measurement counts. A future registry
extension can reference the saved commitments without replaying native outputs.
No provider calls, new votes, targets, scoring, promotion or release occurred.

Replay from the repository root, using the exact relative root names in the recipe:

```text
python -B evaluation-results/hbq-census-fresh96-directory-metadata-v1/census.py --freeze-root <Documents>/<recipe-freeze-root> --outputs-root <Documents>/<recipe-outputs-root> --output <fresh-private-output>
python -B evaluation-results/hbq-census-fresh96-directory-metadata-v1/test_census.py
```

Output must be fresh and outside the repository and retained input roots. It
contains report, private ledger, recipe and implementation, with a completion
receipt written last. Retained historical failures and ambiguity remain intact.
The full research matrix, live collections and prospective gates remain incomplete.

**Later collector check.** The separate [Fresh96 ranking analysis](../competitor-interim-20261214/README.md#did-child20-rank-stories-better)
located the Sol collector as a sibling of the output directory with
`.collector.json` appended. Its bytes match the published result pin.
All 64 saved responses match the collector projections: 63 ordinary
receipt entries and one reconciled terminal message. This resolves the
file location for that analysis. It does not revise this immutable
directory census, replay the native lifecycle or add votes.

### Original file links for the recovered collectors

The [offline file check](receipt_links.py) follows each pinned collector
entry back to its saved output folder. Run from this directory with the
original frozen schedule and both retained output directories:

```text
python -B receipt_links.py SCHEDULE_JSON SOL_ROOT GROK_ROOT
```

The Sol and Grok collectors must be siblings of those directories, with
`.collector.json` and `.reconciled-v1.collector.json` appended respectively.
The check uses the [ranking analysis](../competitor-interim-20261214/fresh96_rank.py)
for its pinned inputs and byte decoding. It emits counts only.

| Historical records | Frozen payload and launch links | Distinct identifiers | Source of final output |
|---|---:|---:|---|
| Sol | 64/64 | 64 local thread IDs | 63 ordinary receipts, one reconciled terminal message |
| Grok | 64/64 | 64 request IDs | 64 reconciled envelopes |

Both sets matched the original prepared records, launch intents, schemas
and outbound payloads. Sol's event streams ended in completed turns.
One contained two completed messages; only the last matched the recorded
answer. An in-memory substitution of the first message for both saved
answer and collector projection failed the event check. Grok's runner
prompts and response envelopes matched the reconstructed requests and
saved responses. The Grok output schedule and all 64 reservation names
matched the expected cells.

These are the same 64 scheduled comparisons per judge, not repeat
judgments. The historical post-launch reconciliation records remain
intact. A local thread or saved request ID does not prove provider
contact counts, internal retries or independent attempts. No historical
executor runs, and this check grants no retry or promotion authority.
