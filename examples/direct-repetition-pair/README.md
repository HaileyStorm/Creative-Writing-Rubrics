# Experimental direct repetition comparison

This optional interface asks a caller-supplied evaluator which of two passages more clearly changes the role or consequence of a recurring phrase. It does not score overall quality, call a provider, or change canonical CWR scoring. Stable repetition can also be artistically effective. The evaluator's reason is unverified model output and may repeat source text; handle it with the same privacy care as the passages.

```python
from hbqrs.direct_repetition_pair import prepare, evaluate

prompt, schema = prepare(passage_a, passage_b)
# Supply an evaluator that accepts prompt/schema bytes and returns JSON bytes.
result = evaluate(passage_a, passage_b, evaluator)
```

`evaluate` calls the evaluator once and returns `A`, `B`, `TIE` or `CANNOT_ASSESS`, the evaluator's reason, and byte hashes. It does not retry errors. The choice is relative to the supplied order. If order sensitivity matters, compare both orders as two explicitly separate calls and retain their results; do not silently retry an ambiguous request.

The historical V1 delimiter-based prompt was used in a [four-pair synthetic diagnostic](../../evaluation-results/hbq-refrain-confound-20261216/README.md). It selected the experimenter's intended changing-function passage in both orders in all four pairs; one pair opposed a simple repeated-word shortcut. The examples were constructed after earlier results, three of four favored that shortcut, the independent review was by an agent, and this is neither human validation nor evidence of general quality improvement. It is an exploratory comparator, not a validated scoring rule.

The default V2 prompt encodes both passages as separate named JSON strings. This prevents a passage containing a `PASSAGE B:` heading from creating the same prompt as a different pair; it does not guarantee a model will obey the labels. V2 changes the model-facing prompt and has not been validated by the V1 study. For exact historical reproduction, explicitly pass `prompt_policy="experimental_direct_repetition_pair_v1"` to `prepare` or `evaluate`. V1 preserves the original bytes and can be ambiguous when passage text contains the delimiter; its hash identifies prompt bytes, not necessarily a unique pair of inputs.
