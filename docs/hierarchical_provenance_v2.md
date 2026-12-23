# Opt-in complete hierarchical provenance reconstruction

For the current long-form producer, use the [v4 verifier](hierarchical_provenance_v4.md).
V2 and [v3](hierarchical_provenance_v3.md) retain their original producer pins.

`hbqrs.hierarchical_provenance_v2.validate_hierarchical_score_provenance_v2`
checks a supplied composite against explicit original inputs. It does not
replace the old provenance validator, renderer defaults, producer arithmetic,
control states, historical reports or receipts. The API is opt-in and returns
the distinct policy `strict_hierarchical_provenance_reconstruction_v2`.

## Why a separate verifier

The existing validator checks weighted-mean IDs/metadata and weakest-unit
selection, while only tail-trim checks its local interval. It does not
reconstruct the combined top interval. Thus a schema-shaped altered local or
top score can pass legacy validation. This is a report self-consistency gap,
not a demonstrated error in the producer's computed scores or evidence of
historical corruption. Old source and artifacts remain immutable.

## Explicit source inputs and supported producer

Supply `hierarchy` plus keyword arguments `profile`, `global_result`,
`local_results` and the same `unit_headings` supplied to the original producer
(or null when none were supplied). Headings affect class/policy metadata even
when the profile uses the default modifier of one.
`global_result` is explicit even when null. Source results are normalized
objects with a `score` field; local results require ordered unique nonblank
scope IDs. A source score is null or a complete finite numeric
observed/lower/upper triplet. Original nonnumeric metadata may be retained as
finite JSON data and is included in the input commitment.

The verifier reconstructs the complete hierarchy through the existing
`compute_hierarchical_score` producer. It supports exact producer source-file
SHA256 `253ee02351584f29010ccd85a226beae752ba558cf6db369b51fb6a0bcb3826f`
and profile-schema SHA256
`755dd8829177e4a8433f4d5747ad8c0acd0b20482a497d766e94f03027dfeeb2`.
Changed resource bytes fail closed, rather than silently repinning. A future
producer/schema needs separate qualification or a separately versioned policy.

Every output field must equal the reconstructed producer's canonical JSON
value: global source interval, requested/effective top weights, local reducer,
local interval, assignments, policies, exclusions, selected unit and combined
top interval. Unknown fields and JSON-distinct numeric/Boolean substitutions
are rejected. Source intervals retain the producer's four-place normalization;
composites retain its six-place rounding and assignment conventions. No epsilon
is added to reconcile an altered hierarchy.

- Weighted mean uses the original positive class modifiers.
- Weakest unit uses the first source-order lowest observed positive-modifier
  unit and preserves that entire interval. Modifier magnitudes do not change
  selection. Its recorded normalized assignment weights remain the producer's
  metadata; they are not reinterpreted as one-hot selection weights.
- Tail trim removes the earliest lowest and latest highest observed units,
  then renormalizes only the retained positive weights.

The unfinished-unit class takes precedence over prologue/epilogue classification,
as in the producer. Zero-modifier units may have null intervals. A disabled local
component is supported for weighted mean and may have a null local interval,
including global-only profiles. The pinned schema requires positive local
weight for weakest and tail-trim reducers; this verifier does not invent a
different disabled-local representation for them. Positive components must
have the observed source intervals required by the producer.

## Trust boundary

The receipt binds captured supplied inputs, the hierarchy, verifier/producer
source-file bytes and schema. Files are checked before and after reconstruction.
This assumes a trusted runtime and stable files; source-file hashes are not
authenticated loaded-code or native-execution attestations. A caller can forge
internally consistent profile, source intervals and hierarchy, so success does
not establish the profile was authorized, the inputs came from a provider, the
underlying judgments were correct, or eligibility/human validity. The verifier
checks arithmetic and metadata coherence only. Source control states retain
their separate original meaning and are not validated or promoted here.

There are no provider, research-loader, scoring-bank, CLI or default-renderer
hooks in this module. Inputs are captured without mutation; success returns a
commitment receipt rather than rewriting the hierarchy. Tests use only invented
intervals, mixed component weights, source-order ties, null disabled components,
zero-modifier units, and local/global/top/weight/metadata alterations.
