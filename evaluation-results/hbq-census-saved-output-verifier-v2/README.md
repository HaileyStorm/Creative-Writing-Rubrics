# Saved census output verifier V2

This optional, offline verifier reconciles the saved exports produced by the
public `hbq-census-pass-b-dispositions-v1` implementations: cohort regeneration
V3, registry continuations V7-V9, and their V14 TRAIN, V13 TRAIN and V14 pilot
metadata exports. It does not execute those historical implementations.

The program is deliberately specific to those versioned contracts. Producer
source hashes, nine cohort namespace IDs, registry transition targets and count
geometry are fixed public contract constants, not a configurable census engine.
No research inputs, results, private manifests or opaque ledgers are included.

## Run

Python 3.10 or newer is required; no third-party package or network is used.
From this directory, the invented behavioral checks run with:

```sh
python -B -m unittest -v test_verify_saved_v2
```

For authorized saved inputs, supply a manifest and its independently retained
SHA-256, map each logical root to a local directory, and choose a fresh output
directory outside every input root:

```sh
python -B verify_saved_v2.py --manifest inputs.json --manifest-sha256 <MANIFEST_SHA256> --root copies=/path/to/authorized/saved-copies --output-root /path/to/new-reconciliation
```

On Windows, provide normal quoted Windows paths instead. An existing output
directory is rejected. Original artifacts are never overwritten. No historical
reader, provider, scoring or capacity operation is performed.

## Input manifest

The exact top-level keys are `schema`, `bundles` and `cohort_exports`;
`schema` is `saved_census_reconciliation_inputs_v1`.

`bundles` has exactly `v3`, `v7`, `v8`, `v9`, `v14`, `v13` and `pilot`.
Every bundle supplies `report`, `terminal`, `recipe`, `implementation`; all
except `v3` also supply `private_ledger`. `cohort_exports` maps the nine fixed
cohort IDs in `IDS` to `report` and `private` pins. Each pin has exactly:

```json
{"root":"copies","locator":"relative/report.json","sha256":"<SHA256>","bytes":123}
```

The complete invented manifest builder in `test_verify_saved_v2.py` demonstrates
the structure. Its synthetic source hashes are overridden only inside tests;
the CLI requires the exact public producer implementation hashes. The fixture
is not a manifest for any real study.

Paths resolve beneath configured roots; pinned artifacts are size-bounded, hash-checked
before JSON interpretation and rechecked before completion. Duplicate JSON keys
and nonfinite numbers are rejected. Opaque private ledger bytes are read and
hashed in full but never JSON-decoded. Supplying the files therefore requires
authority to read those bytes, even though their payloads are not interpreted.
No pointers are followed from the saved metadata into original held bodies.

## V2 provenance semantics

The output is `saved_census_reconciliation_report_v2`. V2 preserves the two
recorded repository-original to control-copy links for the V6 recipe and source.
Their exact public repository pins and matching byte commitments are required;
the saved copies must have the expected basenames in the recorded V6 bundle.
Report and receipt pins still require complete identity. Both references appear
in `v3_v6_provenance_links`; arbitrary locator mismatches are not normalized.
This is declared commitment consistency, not proof that the original paths were
read or that the copies are authentic. Earlier verifiers, reports and producer
contracts retain their meanings; this program neither rewrites them nor changes
a historical admission decision.

Registry edge changes must be the three named unresolved-to-metadata-only
transitions, with prior declarations and V8/V9 namespace entries preserved.
The fixed contract retains 54 unresolved declarations. Null independent-vote and
physical-contact counts stay null; metadata namespaces and edges are not summed
into independent votes. Pilot preparation rows remain distinct from receipts.

## Evidence and disclosure limits

Success checks supplied byte hashes and saved metadata consistency. It does not
replay raw historical inputs or validate source authenticity, native tool or
model admission, human judgments, original reader correctness, remote settlement,
capacity, current custody, global completeness or independence. The complete V6
namespace baseline is not independently reconstructed. Matching hashes do not
turn copies or overlapping namespaces into new observations.

The output preserves source pins taken from the supplied metadata. Those pins
may contain sensitive locators; inspect and sanitize a separate publication
artifact before sharing real outputs. The verifier's own pre/post source-file
checks are file evidence, not loaded-code authentication. Original private inputs
are not distributed here, so the package and invented tests alone cannot
regenerate a real saved census.
