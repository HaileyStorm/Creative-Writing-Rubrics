# Does unexpected wording separate tied imagery grades?

Development only. On [generated similes](../hauser-simile-quality-v1/README.md)
favoring less predictable additions earned .660 after reversing a known
result. On [two-word expressions](../two-word-aptness-v1/README.md) more
predictable wording did better for aptness. Neither establishes a rule
for reader imagery. Test higher surprise on these already exposed poems,
without switching signs after seeing results. No reserve use.

Use the same pinned local quantized multilingual BERT, word splitting,
per-word masking and source-free input as [the simile predictor](../hauser-simile-quality-v1/fit_predict.py).
Here there is no literal source. Use all alphabetic occurrences other
than like and as, case folded for exclusion only. Mask all WordPieces of
one occurrence together; take negative mean natural log probability over
those pieces, then average over occurrences. Keep punctuation as context,
including unknown tokens. Coverage preflight: 41 poems, 348 targets,
none unknown, nine unknown non-targets, maximum input 19 pieces including
special tokens. No truncation. Freeze predictions before joining readers.

Reuse [sensory tie analysis](anchor_strength.py) on the same 40 rated
poems and 51 reader columns. Change only the tie-break variable. Report
both grades' pair credit and changes against original and word-count
tie-break, ties, reversals, raw endpoints and drift, crossed poem/reader
intervals and equal-length sensitivity. The fixed score is deterministic:
subtract the net contribution of pairs tied on both readings from the
stable correct-minus-wrong gain. A repeated tie-break is not a repeat
grade. Show direct vividness separately. No changes to rating levels.

Use the prior screen: at least .02 credit gain for graded imagery on each
pass, no loss to breaking ties by length on either, and positive stable
margin gain after subtracting shared ties. Passing would justify further
testing only. No new model training, external requests or human labels.
