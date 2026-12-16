# Experimental direct story-overall comparator

This optional companion asks an evaluator for one overall story rating from 1 (poor) to 5 (good), or null when it cannot assess the story. It is separate from CWR's diagnostic criteria and does not change the canonical score. It does not produce criterion-level feedback or a calibrated reader rating.

Install CWR from a checkout containing this module (for example, `pip install .` from that checkout), and supply an evaluator of your choice:

```python
from hbqrs.direct_overall import evaluate

def placeholder(prompt: bytes, schema: bytes) -> bytes:
    # Replace with your own evaluator and receipt handling.
    return b'{"rating": 3}'

result = evaluate('Write a story about a train station.', 'A short story.', placeholder)
print(result['rating'])  # The placeholder is not a model judgment.
```

`prepare(writing_prompt, story)` returns the studied prompt and JSON schema bytes without making a call. Both inputs must be nonempty; trailing whitespace is stripped as in the pilot. The evaluator receives those bytes once, and errors propagate without a retry. Valid output is exactly a `rating` field containing an integer 1–5 or null; ambiguous JSON and invalid values are rejected. Local prompt, schema and response SHA-256 values identify bytes, not the evaluator, its account or what a remote system received. The caller owns privacy, permissions, settings and receipt handling. The wording that treats story and prompt as data is not a security boundary.

In the selected [StoryER WP200 development pilot](../../evaluation-results/storyer-wp200-pilot-20261216/README.md), this direct prompt achieved 35/47 pair credit against the authors' released ordering, compared with 29/47 for full CWR and 32/47 for word count on the same 11 stories. The paired story-bootstrap range for CWR minus direct was −0.371 to +0.056. This small selected sample was partly exposed, one planned case remained held, the original human presentation and the transformation of released reference values are unknown, and pairs are dependent. The pilot used Sol/high with a native instruction context beyond this prompt. These results do not establish a general method ranking, independent confirmation or calibration; a different evaluator or context can behave differently.
