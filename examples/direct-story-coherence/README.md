# Experimental direct story-coherence companion

This optional companion asks for one 0–100 judgment of how understandable and
organized a supplied story is. It is separate from CWR's seven-criterion
comprehensibility score, not a replacement for its diagnostic verdicts, a
calibrated reader rating, or a measure of overall literary quality. It is not
enabled by default and does not change canonical scoring.

Install CWR from a checkout containing this companion (for example, `pip install .` from that checkout), then render the studied user prompt locally:

```bash
python examples/direct-story-coherence/render.py --title "Example title" --story path/to/story.txt > coherence-prompt.txt
```

The renderer makes no model call. A caller can supply the prompt and
[schema](schema.json) to an evaluator that supports structured output. The
response is exactly `{"coherence": N}`, where N is an integer from 0 to 100,
or null if the story cannot be assessed. Title and story are stripped only of
trailing whitespace, as in the study. The instruction describes them as data;
that wording alone is not a security boundary. Other instructions, context,
settings and evaluator choice can change the result.

## Python interface

```python
from hbqrs.direct_coherence import evaluate

def placeholder(prompt: bytes, schema: bytes) -> bytes:
    # Replace with your own evaluator and its receipt handling.
    return b'{"coherence": 75}'

result = evaluate("Example title", "A short story.", placeholder)
print(result["coherence"])  # 75 is the placeholder, not a model judgment
```

The evaluator receives immutable prompt and schema bytes and is called once.
Errors propagate; there is no retry. Invalid UTF-8 or JSON, duplicate or extra
fields, nonfinite or out-of-range values and nonintegral numbers are rejected.
The result includes the experimental policy and local prompt, schema and
response SHA-256 hashes. These hashes do not authenticate an evaluator or prove
what a remote system received. The caller owns privacy, authorization,
execution settings and retained evidence.

On the selected 49-story [CoheSentia study](../../evaluation-results/hbq-cohesentia-coherence-20261215/README.md),
this direct judgment achieved 0.914 pairwise credit against trained-rater
holistic consensus, versus 0.853 for the seven-criterion canonical score and
0.902 for its experimental confidence projection. A small [repeatability
study](../../evaluation-results/hbq-cohesentia-repeatability-20261215/README.md)
found one strict pair-order reversal among 66 comparisons on 12 selected
stories. Those are source-specific, dependent observations using the requested
Sol/high condition, not independent validation or a general method ranking.
Other datasets and related direct prompts have mixed results. The original
native instruction context was not limited to this user prompt; this example
does not reproduce the full runtime or authenticate the underlying evaluation.
