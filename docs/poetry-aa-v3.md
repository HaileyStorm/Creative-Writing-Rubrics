# Published aesthetic-appeal comparator V3

`hbqrs.poetry_aa_v3` supplies a portable prompt, provider-facing wire schema and deterministic admission for a separately named poetry comparator. It performs no provider call, loads no human ratings, changes no judge/scorer defaults and retries nothing.

The method is `poetry_aa_published_question_endpoints_wire_v3`. It uses the published question “How aesthetically appealing is the poem?” and the common seven-point endpoints 1 = “very low”, 7 = “very high”, from [Methods / Experimental procedure](https://pmc.ncbi.nlm.nih.gov/articles/PMC12675506/), DOI10.1038/s41597-025-06189-w. It adds no intermediate verbal anchors. The AI role, common context, JSON result, rationale/quotations and abstention rule are an adaptation, not reproduction of the participant procedure or proof of human alignment.

```python
import json
from hbqrs.poetry_aa_v3 import (
    METHOD, contract, present_text, render_prompt, wire_schema,
    validate_response_bytes,
)

raw_poem = b"An invented lantern waits.\nA paper river turns.\nThe empty cup cools.  \n"
presented = present_text(raw_poem)  # Explicit optional transform; save both hashes.
prompt = render_prompt(presented, presented_context=b"No further writing brief supplied.")
provider_schema = wire_schema()   # Give this schema to your chosen caller.
print(contract()["binding"])

# Invented response bytes, not a model result or a human target.
response = {
    "status": "SCORED",
    "result": {"method": METHOD, "score": 4, "rationale": "Invented example.",
               "strengths": [], "limitations": [],
               "evidence": [{"quote": "invented lantern", "explanation": "An explicit image."}]},
    "abstention_reason": None,
}
admission = validate_response_bytes(json.dumps(response).encode("utf-8"), presented)
print(admission["status"])  # SEMANTICS_VALIDATED_ONLY
```

Keep original response bytes when admitting a real supplied response. The API rejects duplicate JSON keys, nonfinite numbers including exponent overflow, invalid UTF-8, excessive depth and responses larger than16MiB. `PoetryAAValidationError.failure_type` identifies a sanitized rejection without quoting supplied text. Returned `response` is the supplied parsed object; validation does not repair it. The poem must be the exact UTF-8 three-line presentation used by the caller. `present_text` is a separate explicit UTF-8-sig decode plus Python `rstrip` transform that preserves internal line breaks; neither rendering nor validation silently applies it.

The wire schema uses only `type`, `properties`, `required`, `additionalProperties`, `enum` and `items`. All object properties are required and objects are closed. Its minimal grammar deliberately permits some semantically invalid combinations. Use `wire_schema()` for provider requests and local admission afterward. Do not send the local semantic schema instead: it includes conditional keywords that [Structured Outputs does not support](https://developers.openai.com/api/docs/guides/structured-outputs).

Local admission requires status/result/abstention consistency; integer scores1–7; nonblank rationale/descriptions/reasons; zero to four strengths/limitations; one to three nonblank exact contiguous poem quotations of at most500 characters; and nonblank explanations. The prompt, wire schema and local semantic schema are independently hash-pinned. Resource drift is rejected rather than silently changing the named contract. `wire_schema()` returns a fresh object, so caller modifications do not mutate future contracts.

The new admission policy is `supplied_poetry_AA_v3_admission_v1`. It binds original response and supplied poem hashes, module source and all three resources. These bindings establish only supplied-byte admission. They do not authenticate native source, verify a transmitted prompt or enabled tools, establish provider/backend execution, validate human ratings, or create a study vote or literary-quality guarantee. Account/model/transport/one-attempt controls belong to the caller. Provider schema acceptance is not established merely by obtaining this local schema.

This additive API does not upgrade V1/V2 comparator requests or any frozen run, change historical receipt meanings, repair rejected evidence, or authorize retries. Existing runs require their original source and assets. A new dispatch must have its own explicitly selected contract and source/request binding; changing a name or schema does not make an occupied or ambiguous request fresh. No private study metadata, held-request inventory or machine-specific route is part of this module.
