# Experimental direct poetry-vividness companion

This optional example asks a model for one 1–7 judgment of the vividness of imagery evoked by a poem. It is a narrow reader-oriented comparison, not an overall poetry-quality score, a calibrated reader rating or a replacement for the CWR image-and-language criteria. It is not included in the default rubric, automatic routing or canonical scoring. Keep the direct result separate from CWR's binary verdicts and use the existing criteria for their separate diagnostic detail.

With a UTF-8 poem file and title, render the user-prompt format used in the 25-poem development study:

```bash
python examples/poetry-vividness-direct/render.py --title "Example title" --poem path/to/poem.txt > vividness-prompt.txt
```

Supply the rendered prompt and [schema.json](schema.json) to an evaluator that supports structured output. The renderer makes no model call. Neither it nor the Python interface manages retries, authenticates an evaluator, or checks whether the poem is suitable to send. Other evaluator instructions and settings can affect the result; matching this user prompt alone does not reproduce the complete study context. The response must be a JSON object with `vividness` as an integer from 1 to 7, or null when it cannot be assessed. Preserve the input, title, model, prompt and response context when comparing results. Whitespace at the end of the poem is removed; all other supplied text is preserved. The studied prompt asks the model to treat both title and poem as data, but this wording alone is not a security boundary.

## Python interface

After installing CWR, an application can use `hbqrs.poetry_vividness.evaluate(title, poem, evaluator)`. The evaluator receives immutable UTF-8 prompt and JSON-schema bytes and returns UTF-8 JSON response bytes. It is called **once**; its errors propagate and this interface does not retry. For example, this local placeholder demonstrates the interface without contacting a model:

```python
from hbqrs.poetry_vividness import evaluate

def placeholder(prompt: bytes, schema: bytes) -> bytes:
    # Replace this placeholder with your evaluator and its own receipt handling.
    return b'{"vividness": 5}'

result = evaluate("Example title", "An example poem.", placeholder)
print(result["vividness"])  # 5; this is the placeholder, not a model judgment
```

The default policy is `experimental_direct_poetry_vividness_v2`: it validates numeric values exactly before admitting them as integers. For example, JSON `5.0` is exactly 5 and is accepted; `5.0000000000000001` is not an integer and is rejected. For reproducing historical v1 behavior only, pass `response_policy="experimental_direct_poetry_vividness_v1"`; v1 used binary floating-point parsing and can round a non-integer into an accepted integer. The result identifies the policy used; this change does not alter old reports or the prompt and schema.

The result gives `vividness` as 1–7 or `None`, a policy identifier, and SHA-256 hashes of the local prompt, schema and response bytes. Invalid JSON, duplicate fields, non-finite values, extra fields and out-of-range results raise `VividnessResponseError`. `prepare(title, poem)` is also available when an application needs to send the prompt itself. These hashes do not prove what a remote model received or authenticate the response. The caller chooses the evaluator and is responsible for permissions, privacy, model settings, retry decisions and retained execution evidence. The interface does not add this result to CWR's canonical score.
On a 25-poem, shared-reader [development panel](../../evaluation-results/hbq-chaudhuri-poetry-vividness-20261215/README.md), direct vividness agreed with reader-mean ordering on 0.742 of strict pairs, versus 0.455 for the six-leaf image-and-language score and 0.711 for word count. An earlier [11-poem pilot](../../evaluation-results/hbq-poetry-vividness-pilot-20261214/README.md) also favored direct vividness over the historical image domain. Results were mixed: on a separate [small paired study](../../evaluation-results/hbq-poetry-imagery-matched-20261215/README.md), direct scored below the image domain. The panels were previously exposed or exposure-qualified, share readers within studies, and do not establish independent validation, reliable absolute calibration, or performance for other forms, evaluators or languages. A score alone is not evidence that a particular image caused a reader response.
