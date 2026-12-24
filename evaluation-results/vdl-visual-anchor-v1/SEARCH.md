# Can a reader find descriptive passages without preselecting sentences?

Development test on the same eight previously opened Oz chapters and
two annotated segment sets only. No new labels or reserve access.
Freeze before inspecting the retrieval results. The earlier unfiltered
lookup hit both annotators on .356 of suggestions; missing lines and
sentence selection matter. Test concentration of visual words rather
than a single striking word.

Rank lines within each chapter by the sum of the three highest visual
means among distinct matched word types. Missing positions contribute
zero to the sum. Use the [original tokenizer and norms](freeze.py).
Compare maximum visual alone, sum of three strongest general sensory
types, total word count, and random eligible lines. Every method then
highlights the same maximum-visual word(s) on the selected line to
isolate the line choice. Exclude lines with no lookup result, reporting
the loss. Use exactly ten lines per chapter; five and twenty are fixed
sensitivities. Split line cutoff ties uniformly in expectation and
share one hit equally across tied highlight positions.

Primary: proportion of the budget whose highlighted word is fully
covered by both annotators. Also report each annotator, precision
for retrieving a line with any jointly marked word, and fraction of
such lines retrieved. Average within chapter then equally over eight
chapters. Report paired 95% percentile ranges over 10,000 chapter
resamples (seed 20190521), chapter wins and boundary ties. A development
pass needs joint hit ≥.60, ≥.05 gain over each control with positive
lower paired limits, and gains for each annotator against both length
and random. No threshold tuning. This measures retrieval on one book,
not literary quality, repeat grading, or independent confirmation.
