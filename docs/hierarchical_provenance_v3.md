# Historical hierarchical provenance reconstruction (v3)

For the current producer use [v4](hierarchical_provenance_v4.md).

`hbqrs.hierarchical_provenance_v3.validate_hierarchical_score_provenance_v3`
is an opt-in check that recomputes a hierarchy from the supplied profile,
normalized global and local score results, and unit headings. It compares the
complete canonical JSON result, including weights, assignments, intervals and
metadata. A mismatch raises `HBQError`.

This separately named policy supports historical `longform.py` SHA-256
`88caf63779924c5a47dc7553cee84d164d389edb46e0fe25635d436140dd9153`
and profile schema SHA-256
`755dd8829177e4a8433f4d5747ad8c0acd0b20482a497d766e94f03027dfeeb2`.
It reuses the v2 JSON and source-interval helpers, whose source hash is included
in the returned receipt and verified before and after reconstruction. These
checks assume a trusted runtime and stable files; they do not authenticate
loaded code. Changed source or schema bytes fail closed.

The score producer's hierarchy calculation is unchanged from the v2-pinned
producer; later long-form changes concern segmentation and report rendering.
The distinct v3 policy records the then-current source rather than silently
changing v2's historical commitment. V2, existing reports and receipts, scoring,
and default workflows remain unchanged. See [the v2 contract](hierarchical_provenance_v2.md)
for the reducer, interval and input conventions, which also apply here.

This verifies arithmetic and metadata consistency of supplied inputs. It does
not establish their origin, authorized profile, underlying judgments, provider
execution, score eligibility, human validity or release readiness.
