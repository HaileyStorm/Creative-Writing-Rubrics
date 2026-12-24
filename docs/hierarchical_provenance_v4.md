# Checking a custom whole-work and chapter score

Before rendering or checking readiness, CWR reconstructs the custom
composite from the report's component scores, requested weights and
declared unit classifications. A stale score or a missing positively
weighted input stops the report. Zero-weight chapters may be unscored.
An explicitly identified chapter cannot serve as the whole-work result.
The check uses recorded classifications, not the text of display labels.
It cannot detect a consistent rewrite of both the inputs and the result.

For a separate comparison with the original inputs, use:

```python
from hbqrs.hierarchical_provenance_v4 import validate_hierarchical_score_provenance_v4

receipt = validate_hierarchical_score_provenance_v4(
    report["hierarchical_score"],
    profile=original_profile,
    global_result=original_whole_work_result,
    local_results=ordered_chapter_results,
    unit_headings=original_headings_by_unit_id,
)
```

Supply the original normalized results and profile, including the same
headings used for prologue and epilogue weighting. The verifier compares
the complete canonical JSON, including the policy and effective weights.
It raises `HBQError` on mismatch. A successful receipt establishes
consistency with those supplied inputs, not their origin or literary validity.

Policy `strict_hierarchical_provenance_reconstruction_v4` checks exactly
one `longform.py` SHA-256 per application build. The current producer
rejects saved reports whose completion policy contradicts the declared
status and uses `e77eeff0e62a276875d80e9e764950674fa768c40d40070f2a0753f988a12ff6`.
For 1.4.10 use its original verifier and producer. That producer
also validates the task contract during standalone report assembly
and uses `0a8a37e2723de3ae508714db098daa6b7e8f84fd0cee781886a0a8088e1cafbf`.
For 1.4.9 use its original verifier and producer. That producer
checks draft identity and front matter exclusions at report assembly
and uses `75b8e20751b723893a94566c17fba18eca1328cbb023aaa93a2b1a7792f807d7`.
For CWR 1.4.8 use its original verifier and producer. That producer
includes the opt-in volume segmentation rule and uses
`8af4d636f2c44bec5a93d391d66dc8c9827277f658f75cd833af5b530e6be84f`.
For the earlier SVG correction at `3788c45` use its original producer
and verifier (`5f996bd38fd68356ccba112cd697f3abdbe55a9bb72dea62d668b99fcc1fe58c`).
For CWR 1.4.5 through 1.4.7 use the corresponding historical build with
`83d3731e71f58cd510c052dd2cc1a60e4c5d5ce15bdc4ba4e65701b3277f7af6`.
For 1.4.4 use its original verifier and producer
(`104f635f33c60eca0fa805f1c82e7374d1e49ae32f82b1496caee53526841daa`).
For a historical 1.4.3 receipt use that build's verifier and producer
(`763177bf13fe37b238a2fe732e7c2b2667d4da0745496514d27d2aceb2421de6`).
The file changed for local plan validation in 1.4.4 and scorer-status
validation in 1.4.5. Composite arithmetic did not change.
It retains the [v3](hierarchical_provenance_v3.md) schema and helper pins.
The [v2](hierarchical_provenance_v2.md) and v3 verifiers require their own
historical producer bytes. A source mismatch is not a reason to substitute
a newer policy in a historical receipt.
