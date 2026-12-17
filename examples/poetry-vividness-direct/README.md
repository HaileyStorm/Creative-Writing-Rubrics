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

For an untitled poem with context, use `evaluate(None, poem, evaluator, context=context)` or `prepare(None, poem, context=context)`. The provider-free CLI renders this variant with `--untitled --poem poem.txt --context context.txt`. Context is optional; its trailing whitespace is removed just like the poem’s. A supplied title or context must be nonempty. When context is omitted it is absent from the JSON payload, and existing titled prompts remain byte-identical.

This reproduces the studied on006648 user-prompt structure, not the complete model or reader experience. Context is supplied data, but the studied instruction explicitly names only the poem and title as data; it is not a prompt-injection boundary.

The default policy is `experimental_direct_poetry_vividness_v2`: it validates numeric values exactly before admitting them as integers. For example, JSON `5.0` is exactly 5 and is accepted; `5.0000000000000001` is not an integer and is rejected. For reproducing historical v1 behavior only, pass `response_policy="experimental_direct_poetry_vividness_v1"`; v1 used binary floating-point parsing and can round a non-integer into an accepted integer. The result identifies the policy used; this change does not alter old reports or the prompt and schema.

The result gives `vividness` as 1–7 or `None`, a policy identifier, and SHA-256 hashes of the local prompt, schema and response bytes. Invalid JSON, duplicate fields, non-finite values, extra fields and out-of-range results raise `VividnessResponseError`. `prepare(title, poem)` is also available when an application needs to send the prompt itself. These hashes do not prove what a remote model received or authenticate the response. The caller chooses the evaluator and is responsible for permissions, privacy, model settings, retry decisions and retained execution evidence. The interface does not add this result to CWR's canonical score.
## Research evidence

| Reader panel | Poems / strict pairs | Direct | CWR image and language | Word count |
| --- | ---: | ---: | ---: | ---: |
| [Chaudhuri vividness](../../evaluation-results/hbq-chaudhuri-poetry-vividness-20261215/README.md) | 25 / 299 | 0.742 | 0.455 | 0.711 |
| [on006648 imagery](../../evaluation-results/hbq-poetry-sensory-reader-20261216/README.md) | 27 / 351 | 0.610 | 0.534 | 0.540 |
| [Porter–Machery imagery](../../evaluation-results/hbq-porter-machery-poetry-imagery-20261216/README.md) | 10 / 45 | 0.367 | 0.256 | 0.467 |

These are matched ordering credits against reader means; a model tie earns half credit and pairs with tied reader means are excluded. The installed API reproduced the title-and-poem prompts and schema from the Chaudhuri and Porter–Machery studies byte for byte. Porter–Machery used the neutral title `Poem`. The on006648 study used the same question and response schema but supplied a null title and separate source context in the prompt. The optional variant above recreates that user-prompt structure. Exact user-prompt reproduction does not reproduce the original model or reader context.

In a [retrospective near-length check](../../evaluation-results/poetry-near-length-sensitivity-20261217/README.md), direct vividness had higher observed credit than both controls on the 52, 61, and 8 strict pairs within 10% of one another in length, respectively. Only Chaudhuri’s conditional intervals excluded zero for both differences; on006648’s crossed zero and Porter–Machery had too few pairs for an interval. The observed length restriction does not isolate a causal effect. Another [small paired comparison](../../evaluation-results/hbq-poetry-imagery-matched-20261215/README.md) found direct below the CWR image diagnostic. These development studies reuse poems and readers within their comparisons. They do not establish general superiority, independent confirmation, or calibrated reader predictions. A direct score does not establish that a particular image caused the reader response.
