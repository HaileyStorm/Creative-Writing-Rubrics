# Original versus revised passages: post-hoc diagnostic

The earlier [synthetic revision pilot](README.md) compared the two feedback arms but did not compare each revision with its original. This follow-up does that for the same four deliberately selected, AI-authored passages. It was planned after the earlier outcomes were known and is not an independent evaluation.

| Outcome among four passages per feedback arm | CWR-informed | Generic |
| --- | ---: | ---: |
| Revision byte-identical to original | 3 | 2 |
| Original preferred in both display orders | 1 | 2 |
| Revision preferred in both display orders | 0 | 0 |
| Other outcomes | 0 | 0 |

Each of the three changed passages was compared with its original twice, swapping A and B. All six judgments preferred the original. The five identical outputs were counted by exact byte comparison, not sent as model judgments. Two display orders are dependent judgments of the same pair, and passages occur in both arms; neither six judgments nor eight arm slots are eight independent stories.

The current-account Sol/high judge was asked to compare literary effectiveness while preserving facts and voice, with ties and inability to assess permitted. It did not receive feedback-arm labels, but the reference original was shown separately and therefore its identity was apparent by matching text. The same model family produced and judged the edits. The selection was outcome-informed, the texts are short and synthetic, and this is not human preference or evidence that any method generally helps or harms revision. It does not resolve whether the edits actually improved or damaged the passages for readers.

Original session 21325 completed and joined with exit code 0; all six native receipts were replayed before the prediction freeze and before opening the saved arm map. Prediction freeze SHA-256 `d0ea879c9cd34dac91ca54416ca13e7bd7d7ecf5340aa25d6f586b9627c67ba6`; plan SHA-256 `764bd83dab5970f582e1a5b52e392244aed6588402cb2508c24862290c5522f2`. The [aggregate](original-comparison.json) contains counts and limitations. The local source texts, edits, predictions and original receipt material remain private. Verification of retained receipts is not independent human assessment or proof of a single physical transmission per request.

The published analyze-original.py is the exact aggregation source. With the retained private plan, freeze and arm map in the study directory, run the same source there with --freeze-sha256 and a new --output; it reproduced aggregate SHA-256 3923bb9e6bdf99fe1524ca170bd1707e0668ad9b347963ef149492a186b8d74b byte-for-byte. These private inputs are required for replay.
