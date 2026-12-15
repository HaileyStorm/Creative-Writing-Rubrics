# Experimental direct poetry-vividness companion

This optional example asks a model for one 1–7 judgment of the vividness of imagery evoked by a poem. It is a narrow reader-oriented comparison, not an overall poetry-quality score, a calibrated reader rating or a replacement for the CWR image-and-language criteria. It is not included in the default rubric, automatic routing or canonical scoring. Keep the direct result separate from CWR's binary verdicts and use the existing criteria for their separate diagnostic detail.

With a UTF-8 poem file and title, render the user-prompt format used in the 25-poem development study:

```bash
python examples/poetry-vividness-direct/render.py --title "Example title" --poem path/to/poem.txt > vividness-prompt.txt
```

Supply the rendered prompt and [schema.json](schema.json) to an evaluator that supports structured output. This example renders only; it does not make a model call, manage retries, authenticate an evaluator, or check whether the poem is suitable to send. Other evaluator instructions and settings can affect the result; matching this user prompt alone does not reproduce the complete study context. The response must be a JSON object with `vividness` as an integer from 1 to 7, or null when it cannot be assessed. Preserve the input, title, model, prompt and response context when comparing results. Whitespace at the end of the poem is removed; all other supplied text is preserved. The studied prompt asks the model to treat both title and poem as data, but this wording alone is not a security boundary.

On a 25-poem, shared-reader [development panel](../../evaluation-results/hbq-chaudhuri-poetry-vividness-20261215/README.md), direct vividness agreed with reader-mean ordering on 0.742 of strict pairs, versus 0.455 for the six-leaf image-and-language score and 0.711 for word count. An earlier [11-poem pilot](../../evaluation-results/hbq-poetry-vividness-pilot-20261214/README.md) also favored direct vividness over the historical image domain. Results were mixed: on a separate [small paired study](../../evaluation-results/hbq-poetry-imagery-matched-20261215/README.md), direct scored below the image domain. The panels were previously exposed or exposure-qualified, share readers within studies, and do not establish independent validation, reliable absolute calibration, or performance for other forms, evaluators or languages. A score alone is not evidence that a particular image caused a reader response.
