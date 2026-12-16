# Refrain versus unproductive loop: controlled diagnostic

On three constructed pairs, the existing seven-question CWR comprehensibility
score and a direct 0–5 plausibility judge tied the progress and loop versions
in **all three pairs**. An experimental confidence projection favored the
progress version twice and the loop once. These are deliberately artificial
examples, not evidence that one kind of repetition is inherently better, nor
human-reference validation.

Each pair has a recurring phrase, common setting and endpoint. In the progress
version the repeated actions gradually change the situation; in the loop version
they repeatedly return to the same state. The expected direction was specified
before grading. The wordings and lengths differ, so the contrast does not isolate
a single linguistic feature. The examples were authored for this test rather than
sampled from a population.

| Method | Progress higher | Tie | Loop higher |
| --- | ---: | ---: | ---: |
| Canonical CWR comprehensibility | 0 | 3 | 0 |
| Experimental confidence projection | 2 | 0 | 1 |
| Direct plausibility | 0 | 3 | 0 |
| Lower repeated-four-word-window fraction | 3 | 0 | 0 |
| Shorter text | 1 | 0 | 2 |

All six canonical scores were 100/100, and all six direct plausibility scores
were 5/5. All six confidence projections also fell in the upper 10% of their
0–1 range, although none was exactly 1. All six cases were assessed by each
method. This is the distribution for these constructed passages, not a general
estimate of saturation.

The lexical control casefolds the text, tokenizes with Python's Unicode word-run
regex, then divides repeated four-word windows beyond their first occurrence by
all four-word windows. Because the examples were constructed around repetition,
its apparent success is unsurprising and does not establish literary judgment.
The direct prompt asks about plausibility rather than specifically rewarding
progress; the seven-leaf bank is likewise a partial coherence measure. The
confidence projection treats stated confidence as if calibrated, which is not
established.

There were no criterion verdict changes in two pairs. In the third, the
intentional-difficulty item was YES for the progress version and NOT_APPLICABLE
for the loop version; that change in applicability can affect a projection. The
three-way score ties do not prove the judges failed to notice repetition, and the
result is not a candidate promotion or a substitute for a prospective human
comparison.

An independent agent read the six passages before grading, without their labels
or expected scores. It identified the intended progress/reset distinction for
all six and found no unavoidable contradiction, while noting some transition and
interpretation ambiguities. Agent review is not human annotation. The six CWR and
six direct judgments completed in one serial Sol/high run, and all 12 retained
native receipts were replayed after the original process joined. This does not
prove backend identity or exact physical transmission count.

The [summary](summary.json) contains aggregate counts, and `project_public.py`
reconstructs it from the hash-bound private aggregate, predictions and lexical
controls. The
source passages, individual judgments and original receipts remain local. The
reproducer does not itself replay native receipts. See the separate
[human-reference comparison](../hbq-loop-aware-coherence-roc-20261214/) for the
more consequential evidence; its repetition-aware direct candidate missed its
predeclared primary screen. No canonical score or release decision changed.
